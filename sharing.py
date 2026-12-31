"""Opt-in transfers. Credentials are only passed to the service specified by the user."""

from datetime import datetime, timezone
import json, re, secrets, urllib.request, urllib.parse, urllib.error
import socket, ssl, threading, time
from providers import NoRedirect


def request(url, data, headers, method="POST", expected=None):
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.build_opener(NoRedirect()).open(req, timeout=240) as r:
            if expected is not None and r.status != expected:
                raise ValueError("Incomplete upload")
            return r.headers, r.read(1048576)
    except urllib.error.HTTPError as ex:
        raise ValueError(
            f"Upload failed (HTTP {ex.code}). Check account permissions and file size."
        ) from None
    except Exception:
        raise ValueError(
            "Transfer interrupted. Verify status before retrying."
        ) from None


def upload(file, service, token, title, recipient="", when="", options=None):
    options = options or {}
    token = token.strip()
    if not re.fullmatch(r"[a-zA-Z0-9._:~+/=-]+", token):
        raise ValueError("Invalid token")
    size = file.stat().st_size
    if service == "telegram":
        if not re.fullmatch(r"(-?\d+|@[a-zA-Z0-9_]+)", recipient):
            raise ValueError("Invalid Telegram chat ID")
        if size > 50_000_000:
            raise ValueError("Choose a clip below 50 MB")
        boundary = secrets.token_hex(18)
        parts = []
        for key, value in [("chat_id", recipient), ("caption", title[:1024])]:
            parts.append(
                f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode()
            )
        kind = "document" if options.get("document") else "video"
        parts.append(
            f'--{boundary}\r\nContent-Disposition: form-data; name="{kind}"; filename="clip.mp4"\r\nContent-Type: video/mp4\r\n\r\n'.encode()
        )
        parts.extend([file.read_bytes(), f"\r\n--{boundary}--\r\n".encode()])
        _, body = request(
            f"https://api.telegram.org/bot{token}/send{kind.capitalize()}",
            b"".join(parts),
            {"Content-Type": "multipart/form-data; boundary=" + boundary},
        )
        if not json.loads(body).get("ok"):
            raise ValueError("Telegram did not confirm delivery")
        return "Telegram ✓"
    headers = {"Authorization": "Bearer " + token, "Content-Type": "application/json"}
    if service == "youtube":
        privacy = options.get("privacy", "private")
        if privacy not in ("private", "public", "unlisted"):
            raise ValueError("Invalid privacy")
        status = {"privacyStatus": "private" if when else privacy}
        if when:
            date = datetime.fromisoformat(when.replace("Z", "+00:00"))
            if not date.tzinfo or date <= datetime.now(timezone.utc):
                raise ValueError("Choose a future time")
            status["publishAt"] = when
        headers.update(
            {"X-Upload-Content-Length": str(size), "X-Upload-Content-Type": "video/mp4"}
        )
        result, _ = request(
            "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
            json.dumps(
                {
                    "snippet": {
                        "title": title[:100] or "ClipForge",
                        "description": options.get("description", "")[:4800],
                        "tags": [
                            t.strip()
                            for t in options.get("tags", "").split(",")
                            if t.strip()
                        ],
                    },
                    "status": status,
                }
            ).encode(),
            headers,
        )
        url = result["Location"]
        if not url.startswith("https://www.googleapis.com/"):
            raise ValueError("Unexpected YouTube upload location")
        with file.open("rb") as f:
            _, body = request(
                url,
                f,
                {
                    "Content-Type": "video/mp4",
                    "Content-Length": str(size),
                    "Authorization": "Bearer " + token,
                },
                "PUT",
            )
        video_id = json.loads(body).get("id")
        if not isinstance(video_id,str) or not video_id.strip():
            raise ValueError("YouTube did not confirm delivery")
        return "YouTube · " + video_id
    if service == "tiktok":
        if not size:
            raise ValueError("Empty video")
        chunk = min(10_000_000, size)
        count = size // chunk
        payload = {
            "source_info": {
                "source": "FILE_UPLOAD",
                "video_size": size,
                "chunk_size": chunk,
                "total_chunk_count": count,
            }
        }
        method = "inbox/video"
        if options.get("direct"):
            import connections

            user = connections.check("tiktok", token)
            privacy = options.get("privacy")
            if (
                user.get("creator_username") != options.get("creator")
                or privacy not in user["privacy_level_options"]
            ):
                raise ValueError("Confirm the TikTok account and privacy first")
            if options.get("branded") and privacy == "SELF_ONLY":
                raise ValueError("Select appropriate branded content privacy")
            meta = dict(
                title=title[:2000],
                privacy_level=privacy,
                brand_content_toggle=bool(options.get("branded")),
                brand_organic_toggle=bool(options.get("own")),
            )
            for k in ("comment", "duet", "stitch"):
                meta["disable_" + k] = bool(
                    user.get(k + "_disabled")
                ) or not options.get(k)
            payload["post_info"] = meta
            method = "video"
        _, body = request(
            f"https://open.tiktokapis.com/v2/post/publish/{method}/init/",
            json.dumps(payload).encode(),
            headers,
        )
        receipt = json.loads(body)
        result = receipt.get("data") or {}
        url = result.get("upload_url", "")
        publish_id = result.get("publish_id")
        if ((receipt.get("error") or {}).get("code") not in (None,"ok")
                or not isinstance(publish_id,str) or not publish_id.strip()
                or not url.startswith("https://")):
            raise ValueError("TikTok did not accept the upload")
        with file.open("rb") as f:
            for i in range(count):
                piece = f.read(chunk if i < count - 1 else size - i * chunk)
                request(
                    url,
                    piece,
                    {
                        "Content-Type": "video/mp4",
                        "Content-Range": f"bytes {i * chunk}-{f.tell() - 1}/{size}",
                    },
                    "PUT", expected=201 if i + 1 == count else 206,
                )
        return "TikTok · " + publish_id
    raise ValueError("Unknown destination")


class Chat:
    """Optional read-only Twitch IRC. Keep only relative timestamps, never message text."""

    def __init__(self, login, channel, token):
        if not all(
            re.fullmatch(r"\w{1,32}", v, re.ASCII) for v in [login, channel, token[:32]]
        ) or not re.fullmatch("[a-zA-Z0-9]+", token):
            raise ValueError("Check Twitch login, channel and chat token")
        self.login, self.channel, self.token = login.lower(), channel.lower(), token
        self.events = []
        self.status = "connecting"
        self.done = threading.Event()
        self.thread = threading.Thread(target=self.listen, daemon=True)

    def listen(self):
        try:
            host = "irc.chat.twitch.tv"
            with (
                socket.create_connection((host, 6697), timeout=10) as raw,
                ssl.create_default_context().wrap_socket(
                    raw, server_hostname=host
                ) as sock,
            ):
                sock.settimeout(1)
                sock.sendall(
                    f"PASS oauth:{self.token}\r\nNICK {self.login}\r\nJOIN #{self.channel}\r\n".encode()
                )
                self.token = ""
                buf = b""
                while not self.done.is_set():
                    try:
                        chunk = sock.recv(65536)
                    except socket.timeout:
                        continue
                    if not chunk:
                        break
                    buf += chunk
                    while b"\r\n" in buf:
                        line, buf = buf.split(b"\r\n", 1)
                        if line.startswith(b"PING "):
                            sock.sendall(b"PONG " + line[5:] + b"\r\n")
                        elif b" JOIN #" in line:
                            self.status = "online"
                        elif b" PRIVMSG #" in line:
                            self.events.append(time.monotonic())
                            self.status = "online"
        except OSError:
            pass
        finally:
            self.token = ""
            self.status = "offline"
