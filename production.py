"""ClipForge media utilities. Only explicit user actions start a recording or download."""

import shutil, subprocess, threading, time, urllib.parse
from pathlib import Path
import tempfile, json, urllib.request, re
import engine, perception, modelcheck

FF = engine.ffmpeg
VIDEO = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".ts", ".avi"}
MODELS = {
    "clip": (
        "sentence-transformers/clip-ViT-B-32",
        "clip",
        ["config.json", "tokenizer.json", "model.safetensors"],
    ),
    "e5": (
        "intfloat/multilingual-e5-small",
        "e5",
        ["config.json", "tokenizer.json", "model.safetensors"],
    ),
    "small": (
        "Systran/faster-whisper-small",
        "whisper-small",
        ["config.json", "tokenizer.json", "vocabulary.txt", "model.bin"],
    ),
    "speech": (
        "dropbox-dash/faster-whisper-large-v3-turbo",
        "whisper-large-v3-turbo",
        [
            "config.json",
            "preprocessor_config.json",
            "tokenizer.json",
            "vocabulary.json",
            "model.bin",
        ],
    ),
    "ast": (
        "MIT/ast-finetuned-audioset-10-10-0.4593",
        "ast",
        ["config.json", "preprocessor_config.json", "model.safetensors"],
    ),
    "face": ("opencv/face_detection_yunet", "", [perception.FACE]),
}
REVISIONS = {
    "clip": "327ab6726d33c0e22f920c83f2ff9e4bd38ca37f",
    "e5": "614241f622f53c4eeff9890bdc4f31cfecc418b3",
    "small": "536b0662742c02347bc0e980a01041f333bce120",
    "speech": "0a363e9161cbc7ed1431c9597a8ceaf0c4f78fcf",
    "ast": "f826b80d28226b62986cc218e5cec390b1096902",
    "face": "3cc26e7f1014a5ee5d74a42acee58bafc9d0a310",
}
model_lock = threading.Lock()


def download_part(url, tmp, size, report):
    offset = tmp.stat().st_size if tmp.exists() else 0
    if offset >= size:
        offset = 0
    try:
        req = urllib.request.Request(url, headers={"Range": f"bytes={offset}-"}) if offset else url
        response = urllib.request.urlopen(req,timeout=80)
    except urllib.error.HTTPError as ex:
        if not offset or ex.code != 416:
            raise
        offset = 0
        response = urllib.request.urlopen(url,timeout=80)
    with response as r:
        if getattr(r,"status",200) == 206:
            if r.headers.get("Content-Range") != f"bytes {offset}-{size-1}/{size}":
                tmp.unlink(missing_ok=True)
                raise ValueError("Unexpected download range")
        else:
            offset = 0
        with tmp.open("ab" if offset else "wb") as w:
            if offset:
                report(offset)
            last = offset
            while blob := r.read(1024*1024):
                if w.tell()+len(blob)>size:
                    raise ValueError("Invalid model size")
                w.write(blob)
                if last + 8*1024*1024 <= w.tell() < size:
                    last = w.tell()
                    report(last)


def install(names, progress):
    if not model_lock.acquire(False):
        raise ValueError("A download is already running.")
    try:
        for i, name in enumerate(names):
            repo, sub, files = MODELS[name]
            folder = perception.MODEL / sub
            folder.mkdir(exist_ok=True, parents=True)
            for j, f in enumerate(files):
                dest = folder / f
                if modelcheck.valid(dest,name,verify=True):
                    progress(i, j, len(files), 1, 1)
                    continue
                remote = ("0_CLIPModel/" if name == "clip" else "") + f
                tmp = dest.with_suffix(dest.suffix + ".part")
                url = ("https://huggingface.co/openai/clip-vit-base-patch32/resolve/3d74acf9a28c67741b2f4f2ea7635f0aaf6f0268/tokenizer.json"
                       if name=="clip" and f=="tokenizer.json" else f"https://huggingface.co/{repo}/resolve/{REVISIONS[name]}/{remote}")
                total = modelcheck.WEIGHTS[name,f][0]
                try:
                    if not modelcheck.valid(tmp,name,f,True):
                        download_part(url, tmp, total, lambda n: progress(i,j,len(files),n,total))
                    if total and tmp.stat().st_size != total:
                        raise ValueError("Incomplete download")
                    if f.endswith(".json"):
                        json.loads(tmp.read_text("utf8"))
                    elif tmp.stat().st_size < (1000 if f.endswith(".txt") else 200000):
                        raise ValueError("Incomplete weights")
                    if not modelcheck.valid(tmp,name,f,True):
                        raise ValueError(f"Checksum mismatch: {name}/{f}")
                    tmp.replace(dest)
                    progress(i, j, len(files), 1, 1)
                finally:
                    if tmp.exists() and tmp.stat().st_size >= total:
                        tmp.unlink(missing_ok=True)
    finally:
        model_lock.release()


def inspect(path):
    import av

    with av.open(str(path)) as c:
        v = c.streams.video[0]
        tracks = [
            (a.metadata.get("language", "") + " " + a.metadata.get("title", "")).strip()
            or str(j + 1)
            for j, a in enumerate(c.streams.audio)
        ]
        duration = float((c.duration or 0) / av.time_base) or float(
            (v.duration or 0) * v.time_base
        )
        return dict(
            duration=duration,
            width=v.codec_context.width,
            height=v.codec_context.height,
            tracks=tracks,
            proxy=path.suffix.lower() not in {".mp4", ".webm", ".m4v"}
            or v.codec_context.name not in {"h264", "vp9", "vp8", "av1"}
            or bool(
                tracks
                and c.streams.audio[0].codec_context.name
                not in ("aac", "opus", "mp3", "vorbis")
            ),
        )


def movie_scenes(path, start, end, options):
    threshold = max(0.05, min(0.95, float(options.get("sensitivity", 0.28))))
    cmd = [
        str(FF),
        "-nostdin",
        "-v",
        "error",
        "-ss",
        str(start),
        "-t",
        str(end - start),
        "-i",
        str(path),
        "-an",
        "-vf",
        f"fps=4,scale=256:-2,select='gt(scene,{threshold})',metadata=print:key=lavfi.scene_score:file=-",
        "-f",
        "null",
        "-",
    ]
    cp = subprocess.run(cmd, capture_output=True, creationflags=0x08000000)
    if cp.returncode:
        raise ValueError("Cannot scan scenes")
    cuts = [
        (float(score), start + float(t))
        for t, score in re.findall(
            r"pts_time:([0-9.]+)\s+lavfi.scene_score=([0-9.]+)",
            cp.stdout.decode("utf8", "ignore"),
        )
    ]
    duration = options["seconds"]
    selected = []
    options["_centers"] = {}
    for score, at in sorted(cuts, reverse=True):
        if not start <= at < end:
            continue
        s = max(start, min(end - duration, at - duration * 0.38))
        e = min(s + duration, end)
        if any(
            min(e, b) > max(s, a) for a, b, *_ in selected + options.get("exclude", [])
        ):
            continue
        options["_centers"][round(s, 3)] = at
        selected.append([round(s, 3), round(e, 3), f"scene · {round(score * 100)}%"])
        if len(selected) >= options["limit"]:
            break
    return selected


def stream_error(exc):
    """Expose a short status without echoing private stream URLs or service responses."""
    reason = str(exc).casefold()
    code = getattr(exc, "code", None)
    if code == 429 or "429" in reason:
        return "quota"
    if code in (401,403) or any(t in reason for t in ("403", "401", "sign in", "login required", "private video")):
        return "access"
    if "live stream recording is not available" in reason or "ended" in reason:
        return "ended"
    if any(t in reason for t in ("offline","not live","no accessible live","is not currently live")):
        return "offline"
    if isinstance(exc, TimeoutError) or "timed out" in reason:
        return "timeout"
    if isinstance(exc, ValueError):
        return "invalid"
    return "connection"


def probe_live(url):
    try:
        source = resolve_live(url)
        if urllib.parse.urlsplit(url).path.lower().endswith(".m3u8"):
            with urllib.request.urlopen(source,timeout=10) as result:
                data = result.read(131072)
            if not data.lstrip().startswith(b"#EXTM3U"):
                return "invalid"
            if b"#EXT-X-ENDLIST" in data:
                return "ended"
        return "online"
    except Exception as exc:
        return stream_error(exc)


def resolve_live(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or not u.hostname or u.username or u.password:
        raise ValueError("HTTPS required")
    if u.path.lower().endswith(".m3u8"):
        return url
    if not any(
        u.hostname == host or u.hostname.endswith("." + host)
        for host in [
            "youtube.com",
            "youtu.be",
            "kick.com",
            "twitch.tv",
            "vkvideo.ru",
            "vk.com",
            "tiktok.com",
        ]
    ):
        raise ValueError("Use YouTube, Twitch, Kick, VK, TikTok or HTTPS .m3u8")
    import yt_dlp

    with yt_dlp.YoutubeDL(
        dict(
            format="best[protocol^=m3u8][height<=1080]/best[protocol^=m3u8]/best",
            noplaylist=True,
            quiet=True,
            no_warnings=True,
            cachedir=False,
            socket_timeout=15,
            retries=1,
        )
    ) as dl:
        info = dl.extract_info(url, download=False)
    if not info.get("is_live") or not info.get("url", "").startswith("https://"):
        raise ValueError("No accessible live video")
    return info["url"]


def hls_window(url):
    """Read sequence and durations only. Never persist URLs from a playlist."""
    if not urllib.parse.urlsplit(url).path.lower().endswith(".m3u8"):
        return None
    try:
        with urllib.request.urlopen(url,timeout=5) as res:
            raw = res.read(512001)
        if len(raw)>512000 or not raw.startswith(b"#EXTM3U"):
            return None
        seq = re.search(rb"#EXT-X-MEDIA-SEQUENCE:(\d+)",raw)
        durations = [float(t) for t in re.findall(rb"(?m)^#EXTINF:([0-9.]+)",raw)]
        if durations and min(durations)>0:
            return (int(seq[1]) if seq else 0,durations,b"#EXT-X-ENDLIST" in raw)
    except (OSError,ValueError):
        pass
    return None


def resume_position(initial, window, elapsed):
    first, durations, ended = window
    skipped = first - initial
    if skipped > 0:
        # A sliding window dropped old segments. Estimate only across the missing span.
        elapsed -= skipped * durations[0]
    elif skipped < 0:
        elapsed += sum(durations[:-skipped])
    index = 0
    while index < len(durations) and elapsed >= durations[index] - .12:
        elapsed -= durations[index]
        index += 1
    return index, max(0,elapsed), elapsed < -.15


class Capture:
    """One bounded recording session. Publish only closed playable segments."""

    def __init__(self, folder, url, interval, minutes, options, add, local=False):
        self.folder = folder
        self.url = url
        self.interval = max(2 if local else 15, min(300, int(interval)))
        self.limit = 60 * max(1, min(720, int(minutes)))
        self.options = options
        self.add = add
        self.local = local
        self.queue = []
        self.status = "connecting"
        self.history = []
        self.lines = []
        self.pending = []
        self.complete = []
        self.stop_event = threading.Event()
        self.chat = None
        self.process = None
        self.error = ""
        self.lock = threading.Lock()
        self.thread = threading.Thread(target=self.run, daemon=True)

    def analyze(self, file, dur, options):
        import discovery

        self.lines = []
        if not options:
            return []
        lines = (
            discovery.captions(file, 0, dur, options.get("lang", ""))
            if options.get("autoSpeech")
            else []
        )
        self.lines = lines
        hits = discovery.find(file, 0, dur, options, lines)
        offset = options.get("_captureOffset")
        if offset is None:
            offset = int(file.stem.split("-")[-1]) * self.interval
        import intelligence
        self.history = [v for v in self.history if v > offset - 3600]
        ranked = [[a+offset,b+offset,*rest] for a,b,*rest in hits]
        chosen = intelligence.hourly(ranked, max(1,int(options.get("hour",999))),
                                     len(ranked), [(t,t) for t in self.history])
        self.history.extend(row[0] for row in chosen)
        return sorted([[a-offset,b-offset,*rest] for a,b,*rest in chosen])

    def poll(self):
        with self.lock:
            rows, self.queue = self.queue, []
        return dict(
            status=self.status,
            error=self.error,
            clips=rows,
            folder=str(self.folder),
            chat=self.chat.status if self.chat else "",
        )

    def stop(self):
        self.stop_event.set()
        p = self.process
        if p and p.poll() is None:
            try:
                p.stdin.write(b"q\n")
                p.stdin.flush()
            except (OSError,ValueError):
                pass

    def note(self,reason):
        try:
            with (self.folder/"capture.log").open("a",encoding="utf8") as log:
                print(time.strftime("%Y-%m-%d %H:%M:%S"),reason,file=log)
        except OSError:
            pass

    def supervise(self,p):
        index, size, last_write = 0, -1, time.monotonic()
        while p.poll() is None:
            try:
                while (self.folder / f"Live-{index+1:05}.mp4").exists():
                    index += 1
                    size = -1
                current = self.folder / f"Live-{index:05}.mp4"
                written = current.stat().st_size if current.exists() else 0
                if written != size:
                    size, last_write = written, time.monotonic()
                elif time.monotonic() - last_write > max(90, self.interval + 30):
                    self.error = "connection"
                    self.note("capture stalled")
                    self.stop()
                if shutil.disk_usage(self.folder).free<512*1024**2:
                    self.error="space"
                    self.note("low disk space")
                    self.stop()
            except OSError:
                self.error="space"
                self.stop()
            if self.stop_event.wait(1):
                try:
                    p.wait(timeout=6)
                except subprocess.TimeoutExpired:
                    p.terminate()
                break

    def start_process(self, cmd):
        p = self.process = subprocess.Popen(
            cmd, cwd=self.folder, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE, creationflags=0x08000000,
        )
        self.network_failure = False
        def read_errors():
            with p.stderr:
                for line in p.stderr:
                    if any(mark in line.lower() for mark in (
                        b"failed to reload playlist", b"error during demuxing",
                        b"connection reset", b"connection timed out", b"http error 5",
                    )):
                        self.network_failure = True
        self.reader = threading.Thread(target=read_errors,daemon=True)
        self.reader.start()
        self.watcher = threading.Thread(target=self.supervise,args=(p,),daemon=True)
        self.watcher.start()
        self.status = "recording"
        return p

    def run(self):
        try:
            try:
                url = str(self.url) if self.local else resolve_live(self.url)
            except Exception as exc:
                self.error = stream_error(exc)
                self.note(self.error)
                self.status = "done"
                return
            if self.stop_event.is_set():
                self.status = "done"
                return
            args = ["-re"] if self.local else []
            if not self.local or url.startswith(("https://", "http://")):
                args.extend([
                    # HLS playlists without Content-Length end at a normal socket close.
                    # Retrying that EOF indefinitely prevents the demuxer reading the list.
                    "-reconnect","1","-reconnect_streamed",
                    "0" if urllib.parse.urlsplit(url).path.lower().endswith(".m3u8") else "1",
                    "-reconnect_on_network_error","1","-reconnect_on_http_error","5xx",
                    "-reconnect_delay_max","8","-reconnect_max_retries","4",
                    "-rw_timeout",
                    "16000000",
                    "-protocol_whitelist",
                    "http,tcp" if self.local else "https,tls,tcp,crypto,httpproxy",
                ])
            cmd = [
                str(FF),
                "-hide_banner",
                "-loglevel",
                "error",
                *args,
                "-i",
                url,
                "-t",
                str(self.limit),
                "-map",
                "0:v:0",
                "-map",
                "0:a:0?",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "22",
                "-pix_fmt",
                "yuv420p",
                "-force_key_frames",
                f"expr:gte(t,n_forced*{self.interval})",
                "-c:a",
                "aac",
                "-f",
                "segment",
                "-segment_time",
                str(self.interval),
                "-segment_time_delta",
                "0.05",
                "-reset_timestamps",
                "1",
                "Live-%05d.mp4",
            ]
            import encoding11
            cpu_cmd = cmd
            device = encoding11.choose(FF, getattr(self, "encoder", "cpu"))
            if device:
                i = cmd.index("-c:v")
                cmd = cmd[:i] + encoding11.arguments(device) + cmd[i+6:]
                self.note("encoder " + device)
            window = hls_window(url)
            initial = None
            if window:
                first, lengths, ended = window
                initial = first + (0 if ended else max(0,len(lengths)-3))
            retries = 0
            base_time = 0.0
            p = self.start_process(cmd)
            started = time.monotonic()
            if self.chat:
                self.chat.thread.start()
            if self.stop_event.is_set():
                self.stop()
            j = 0
            elapsed = 0.0
            while True:
                file = self.folder / f"Live-{j:05}.mp4"
                finished = p.poll() is not None
                if finished and device and not j and p.returncode and not self.stop_event.is_set():
                    try:
                        has_frames = file.exists() and inspect(file)["duration"] > .05
                    except Exception:
                        has_frames = False
                    if not has_frames:
                        self.reader.join(timeout=2)
                        self.note("hardware startup failed, retry CPU")
                        if file.exists():
                            file.rename(self.folder / "gpu-start-failed.mp4")
                        device, cmd = None, cpu_cmd
                        p = self.start_process(cmd)
                        started = time.monotonic()
                        continue
                if file.exists() and (
                    finished or (self.folder / f"Live-{j + 1:05}.mp4").exists()
                ):
                    j += 1
                    try:
                        meta = inspect(file)
                    except Exception as exc:
                        self.note(f"skip {file.name} {type(exc).__name__}")
                        self.error=self.error or "segment"
                        elapsed += self.interval
                        continue
                    dur = meta["duration"]
                    offset = elapsed
                    elapsed += dur
                    if dur < 0.2:
                        continue
                    try:
                        options = dict(self.options or {})
                        if options:
                            options["_captureOffset"] = offset
                        if self.chat:
                            begin = started + offset
                            options["chat"] = [
                                v - begin
                                for v in self.chat.events
                                if begin <= v < begin + dur
                            ]
                            options.setdefault("delay", -3)
                            options.setdefault("chatWeight", 4)
                            self.chat.events[:] = [
                                v for v in self.chat.events if v >= begin + dur
                            ]
                        if options.get("whole"):
                            self.complete.append((file, dur, options.copy()))
                            if options.get("after"):
                                continue
                        if self.options and self.options.get("after"):
                            self.pending.append((file, dur, options))
                            continue
                        hits = self.analyze(file, dur, options)
                    except Exception as exc:
                        self.note(f"scan {file.name} {type(exc).__name__}")
                        self.error = "scan"
                        hits = []
                    with self.lock:
                        self.queue.append(
                            [self.add(file), file.name, dur, hits, self.lines]
                        )
                    continue
                if finished:
                    self.reader.join()
                    failed = self.network_failure or p.returncode != 0
                    if failed and not self.stop_event.is_set() and elapsed < self.limit - .5:
                        self.note(f"checking input at {elapsed:.2f}s")
                        self.status = "reconnecting"
                        restart = None
                        while initial is not None and retries < 4:
                            retries += 1
                            if self.stop_event.wait(min(4,retries)):
                                break
                            window = hls_window(url)
                            if not window:
                                continue
                            index, seek, gap = resume_position(initial,window,elapsed-base_time)
                            if index >= len(window[1]):
                                if window[2]:
                                    # A closed HTTP response can produce a network warning
                                    # even though FFmpeg consumed the entire final playlist.
                                    if j and not p.returncode and not gap:
                                        failed = False
                                        self.note("final playlist complete")
                                    break
                                continue
                            if gap:
                                initial, base_time = window[0], elapsed
                                self.note(f"gap before segment {j}")
                                self.error = "segment"
                            restart = cmd.copy()
                            restart[restart.index("-t")+1] = str(self.limit-elapsed)
                            at = restart.index("-i")
                            # Input seeking on a live HLS stream can skip the selected
                            # segment and freeze on the next keyframe. Trim only after
                            # decoding. Ignore sub-frame and muxer padding on restart.
                            seek = seek if seek > .25 else 0.0
                            initial = window[0] + index
                            base_time = elapsed - seek
                            if window[2]:
                                seek += sum(window[1][:index])
                            else:
                                restart[at:at] = ["-live_start_index",str(index)]
                            if seek:
                                pos = restart.index("-t")
                                restart[pos:pos] = ["-ss",str(round(seek,3))]
                            restart[-1:-1] = ["-segment_start_number",str(j)]
                            break
                        if restart and not self.stop_event.is_set():
                            p.stdin.close()
                            self.watcher.join()
                            p = self.start_process(restart)
                            self.note(f"resumed at segment {j}")
                            continue
                        if failed and not self.stop_event.is_set():
                            self.error = "connection"
                    if self.complete:
                        import broadcast

                        self.status = "scanning"
                        try:
                            broadcast.conclude(self)
                        except Exception:
                            self.error = "assembly"
                            if self.options.get("after"):
                                self.pending = self.complete
                    if self.pending:
                        self.status = "scanning"
                    for file, dur, options in self.pending:
                        try:
                            hits = self.analyze(file, dur, options)
                        except Exception:
                            self.error = "scan"
                            hits = []
                        with self.lock:
                            self.queue.append(
                                [self.add(file), file.name, dur, hits, self.lines]
                            )
                    break
                if (
                    shutil.disk_usage(self.folder).free < 256 * 1024 * 1024
                    and not self.stop_event.is_set()
                ):
                    self.error = "space"
                    self.stop()
                if self.stop_event.is_set():
                    try:
                        p.wait(timeout=6)
                    except subprocess.TimeoutExpired:
                        p.terminate()
                time.sleep(0.25)
            if not self.stop_event.is_set() and (p.returncode or j == 0):
                self.note(f"ffmpeg exit={p.returncode} segments={j}")
                self.error = "connection"
            self.status = "done"
        except Exception as exc:
            self.note(type(exc).__name__)
            self.error = "connection"
            self.status = "done"
        finally:
            if self.chat:
                self.chat.done.set()
            if self.process:
                if self.process.poll() is None:
                    self.process.terminate()
                self.process.wait()
                self.process.stdin.close()


def helpers(path, start, end, ff, audio):
    if audio:
        return engine.envelope(path, start, end)
    import base64

    step = max(0.01, (end - start) / 12)
    raw = ff(
        [
            "-ss",
            start,
            "-i",
            path,
            "-t",
            end - start,
            "-vf",
            f"fps=1/{step}:round=up,scale=176:100:force_original_aspect_ratio=increase,crop=176:100,tile=12x1",
            "-frames:v",
            "1",
            "-c:v",
            "mjpeg",
            "-f",
            "image2pipe",
            "pipe:1",
        ]
    )
    return base64.b64encode(raw).decode("ascii")


def stream_folder(base):
    root = Path(base or Path.home() / "Videos" / "ClipForge")
    root.mkdir(exist_ok=True, parents=True)
    if shutil.disk_usage(root).free < 512 * 1024 * 1024:
        raise ValueError("Not enough disk space")
    return Path(tempfile.mkdtemp(prefix="Stream-", dir=root))
