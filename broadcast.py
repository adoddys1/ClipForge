"""Whole-session highlights and opt-in polling of public YouTube channel tabs."""

import re, shutil, subprocess, urllib.parse
import discovery, intelligence, production


def conclude(session):
    chunks = session.complete
    if not chunks:
        return
    opts = dict(session.options)
    target = session.folder / "Session.mp4"
    if len(chunks) == 1:
        target = chunks[0][0]
    else:
        if (
            shutil.disk_usage(session.folder).free
            < sum(f.stat().st_size for f, *_ in chunks) + 256 * 1024**2
        ):
            raise OSError("Not enough disk space for session")
        if not all(re.fullmatch(r"Live-\d+\.mp4", p.name) for p, *_ in chunks):
            raise ValueError("Unexpected segment")
        playlist = session.folder / "session.ffconcat"
        playlist.write_text(
            "ffconcat version 1.0\n"
            + "".join(f"file '{p.name}'\nduration {d:.6f}\n" for p, d, _ in chunks),
            "ascii",
        )
        subprocess.run(
            [
                production.FF,
                "-v",
                "error",
                "-nostdin",
                "-n",
                "-f",
                "concat",
                "-safe",
                "1",
                "-i",
                playlist,
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                target,
            ],
            capture_output=True,
            check=True,
            creationflags=0x08000000,
        )
    duration = production.inspect(target)["duration"]
    offset = 0
    chat = []
    for _, dur, o in chunks:
        chat.extend(offset + t for t in o.get("chat", []))
        offset += dur
    opts.update(chat=chat, smart=True, adaptive=True, limit=250)
    cues = []
    hits = []
    try:
        if opts.get("autoSpeech"):
            cues = discovery.captions(target, 0, duration, opts.get("lang", ""))
        candidates = discovery.find(target, 0, duration, opts, cues)
        hits = intelligence.hourly(
            candidates,
            max(1, int(opts.get("hour", 10))),
            max(1, int(opts.get("total", 10))),
        )
    except Exception:
        session.error = "scan"
    with session.lock:
        session.queue.append(
            [session.add(target), target.name, duration, hits, cues, "final"]
        )


def channel_tabs(url):
    u = urllib.parse.urlsplit(url)
    if u.scheme != "https" or u.netloc not in (
        "youtube.com",
        "www.youtube.com",
        "m.youtube.com",
    ):
        raise ValueError("Enter a YouTube channel URL")
    path = urllib.parse.unquote(u.path).rstrip("/")
    path = re.sub("/(videos|streams|live|featured|shorts)$", "", path)
    if not re.fullmatch(r"(?:/@[\w.\-]+|/(?:channel|c|user)/[\w.\-]+)", path):
        raise ValueError("Use a channel URL, e.g. https://www.youtube.com/@channel")
    return [
        "https://www.youtube.com" + urllib.parse.quote(path, safe="/@") + "/" + tab
        for tab in ("videos", "streams")
    ]


def uploads(url):
    import yt_dlp

    videos = {}
    good = 0
    with yt_dlp.YoutubeDL(
        dict(
            extract_flat=True,
            playlistend=12,
            quiet=True,
            no_warnings=True,
            cachedir=False,
            socket_timeout=12,
            retries=1,
        )
    ) as dl:
        for i, tab in enumerate(channel_tabs(url)):
            try:
                entries = list(dl.extract_info(tab, download=False).get("entries", []))
            except Exception:
                continue
            good += 1
            for v in entries:
                if not isinstance(v, dict) or not isinstance(v.get("id"), str):
                    continue
                key = v["id"]
                if not re.fullmatch(r"[-\w]{11}", key, re.ASCII):
                    continue
                if (
                    "/shorts/" in str(v.get("url"))
                    or v.get("live_status") in ("is_live", "is_upcoming", "post_live")
                    or v.get("is_live")
                ):
                    continue
                if i and not v.get("duration") and v.get("live_status") != "was_live":
                    continue
                title = v.get("title")
                videos[key] = title if isinstance(title, str) and title else key
    if not good:
        raise ValueError("Channel not available")
    return list(videos.items())
