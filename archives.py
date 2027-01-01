"""Public VOD watchlists. Only canonical IDs are kept in channel state."""
import re
import urllib.parse
from pathlib import Path
import shutil
import tempfile
import settings
import production

UUID = r"[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}"


def channel(url):
    u = urllib.parse.urlsplit(url)
    host = u.netloc.lower().removeprefix("www.")
    name = u.path.strip("/").removesuffix("/videos").lower()
    if (u.scheme != "https" or host not in ("twitch.tv", "kick.com")
            or not re.fullmatch(r"[a-z0-9_-]{1,50}", name)
            or name in ("videos", "directory", "clips", "categories")):
        raise ValueError("Use a public Twitch/Kick channel URL")
    return host, name


def address(url, key):
    host, name = channel(url)
    if host == "twitch.tv" and re.fullmatch(r"\d{1,20}", key):
        return "https://www.twitch.tv/videos/" + key
    if host == "kick.com" and re.fullmatch(UUID, key):
        return f"https://kick.com/{name}/videos/{key}"
    raise ValueError("Invalid archive ID")


def feed(url):
    import yt_dlp
    host, name = channel(url)
    link = (f"https://www.twitch.tv/{name}/videos?filter=archives&sort=time"
            if host == "twitch.tv" else f"https://kick.com/{name}/videos")
    results = {}
    with yt_dlp.YoutubeDL(dict(extract_flat=True, playlistend=30, quiet=True,
                              no_warnings=True, cachedir=False, socket_timeout=15, retries=1)) as dl:
        data = dl.extract_info(link, download=False)
        if not isinstance(data, dict) or data.get("entries") is None:
            raise ValueError("Archive unavailable")
        for item in data["entries"]:
            if not isinstance(item, dict) or item.get("is_live") or item.get("live_status") in (
                    "is_live", "is_upcoming", "post_live"):
                continue
            if item.get("availability") not in (None, "public", "unlisted"):
                continue
            key = str(item.get("id") or "").lower()
            if host == "twitch.tv":
                key = key.removeprefix("v")
            try:
                address(url, key)
            except ValueError:
                continue
            results[key] = str(item.get("title") or key)[:200]
    return list(results.items())


def fetch(url, key, app, height=1080):
    """Stage next to the destination to avoid a second multi-gigabyte copy."""
    import yt_dlp
    host, name = channel(url)
    source = address(url, key)
    if height not in (160,360,480,720,1080):
        raise ValueError("Invalid archive resolution")
    folder = Path(settings.read().get("output") or Path.home() / "Videos/ClipForge")
    folder = folder / "Channels" / host / ("channel-" + name)
    folder.mkdir(exist_ok=True, parents=True)
    target=folder / f"{key}-{height}p.mp4"
    if target.is_file():
        production.inspect(target)
        return [app.add(target),key]
    stage=folder / (".partial-"+key+"-"+str(height))
    stage.mkdir(exist_ok=True)
    video=stage/"recording.mp4"
    def select(info, **kwargs):
        if info.get("is_live") or info.get("live_status") in ("is_live","is_upcoming","post_live"):
            raise ValueError("Archive not ready")
    def check_free(data):
        if shutil.disk_usage(stage).free < 256*1024*1024:
            raise ValueError("Free some disk space / Освободите место на диске")
    check_free(None)
    opts=dict(quiet=True,no_warnings=True,cachedir=False,noplaylist=True,
              ffmpeg_location=str(app.FF),socket_timeout=20,retries=2,fragment_retries=3,
              outtmpl=str(video),format=f"best[height<={height}][vcodec^=avc][ext=mp4]",
              skip_unavailable_fragments=False,concurrent_fragment_downloads=4,
              continuedl=True,match_filter=select,progress_hooks=[check_free])
    try:
        with yt_dlp.YoutubeDL(opts) as dl:
            raw=dl.extract_info(source,download=True)
        if not raw or not video.is_file():
            raise ValueError("Archive unavailable")
        select(raw)
    except yt_dlp.utils.DownloadError:
        raise ValueError("Archive unavailable or interrupted. Try again / Запись недоступна или загрузка прервана") from None
    try:
        meta=production.inspect(video)
        duration=raw.get("duration")
        if not meta["duration"] or (duration and abs(float(duration)-meta["duration"])>15):
            raise ValueError("Incomplete recording / Запись неполная")
    except Exception:
        video.unlink(missing_ok=True)
        raise
    video.rename(target)
    try:
        stage.rmdir()
    except OSError:
        pass
    return [app.add(target),raw.get("title") or key]


def chat_times(lines):
    import json
    from collections import Counter
    counts = Counter()
    for line in lines:
        try:
            item = json.loads(line)["replayChatItemAction"]
            ms = int(item["videoOffsetTimeMsec"])
            if 0 <= ms < 86400000 and any("addChatItemAction" in x for x in item.get("actions",[])):
                counts[ms//1000] += 1
        except (ValueError, KeyError, TypeError, AttributeError):
            continue
    return [t for t in sorted(counts) for _ in range(min(counts[t],20))][:150000]


def youtube_chat(key):
    import yt_dlp
    if not re.fullmatch(r"[-a-zA-Z0-9_]{11}",key):
        raise ValueError("Invalid video")
    with tempfile.TemporaryDirectory() as work:
        options = dict(quiet=True, no_warnings=True, cachedir=False, socket_timeout=12,
                       retries=1, noplaylist=True, skip_download=True, writesubtitles=True,
                       subtitleslangs=["live_chat"], outtmpl=str(Path(work)/"replay.%(ext)s"),
                       match_filter=lambda info, **kw: "live" if info.get("is_live") else None)
        with yt_dlp.YoutubeDL(options) as dl:
            dl.extract_info("https://www.youtube.com/watch?v="+key,download=True)
        for path in Path(work).glob("*.live_chat.json"):
            with path.open(encoding="utf8") as source:
                return chat_times(source)
    return []
