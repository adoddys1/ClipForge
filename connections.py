"""Manual OAuth for registered desktop clients. No credentials in preferences or logs."""

import base64, hashlib, json, secrets, urllib.parse, time, webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
import sharing


def authorize(service, client, secret, port):
    if not client or service not in ("youtube", "tiktok"):
        raise ValueError("Enter a registered desktop application ID")
    youtube = service == "youtube"
    verifier = secrets.token_urlsafe(55)
    sha = hashlib.sha256(verifier.encode())
    challenge = (
        base64.urlsafe_b64encode(sha.digest()).decode().rstrip("=")
        if youtube
        else sha.hexdigest()
    )
    csrf = secrets.token_urlsafe(32)
    result = {}

    class Callback(BaseHTTPRequestHandler):
        # A browser can open a speculative connection before sending the callback.
        timeout = 3

        def log_message(self, *args):
            pass

        def do_GET(self):
            path = urllib.parse.urlsplit(self.path)
            q = urllib.parse.parse_qs(path.query)
            if path.path != "/callback" or q.get("state") != [csrf]:
                self.send_error(400)
                return
            result["code"] = q.get("code", [""])[0]
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(b"Return to ClipForge. You can close this tab.")

    with HTTPServer(("127.0.0.1", int(port)), Callback) as server:
        redirect = f"http://127.0.0.1:{server.server_port}/callback"
        login = (
            "https://accounts.google.com/o/oauth2/v2/auth"
            if youtube
            else "https://www.tiktok.com/v2/auth/authorize/"
        )
        client_field = "client_id" if youtube else "client_key"
        args = {
            client_field: client,
            "redirect_uri": redirect,
            "response_type": "code",
            "state": csrf,
            "scope": "https://www.googleapis.com/auth/youtube.upload"
            if youtube
            else "video.upload,video.publish",
            "code_challenge": challenge,
            "code_challenge_method": "S256",
        }
        if not webbrowser.open(login + "?" + urllib.parse.urlencode(args)):
            raise ValueError("Cannot open the login page. Check your default browser.")
        server.timeout = 1
        end = time.monotonic() + 180
        while not result and time.monotonic() < end:
            server.handle_request()
    if not result.get("code"):
        raise ValueError("Login canceled or timed out")
    token_url = (
        "https://oauth2.googleapis.com/token"
        if youtube
        else "https://open.tiktokapis.com/v2/oauth/token/"
    )
    fields = {
        "code": result["code"],
        client_field: client,
        "client_secret": secret,
        "redirect_uri": redirect,
        "grant_type": "authorization_code",
        "code_verifier": verifier,
    }
    _, body = sharing.request(
        token_url,
        urllib.parse.urlencode(fields).encode(),
        {"Content-Type": "application/x-www-form-urlencoded"},
    )
    token = json.loads(body).get("access_token")
    if not token:
        raise ValueError("No access token returned")
    return token


def check(service, token):
    if service == "telegram":
        import re

        if not re.fullmatch(r"[0-9]+:[\w-]+", token):
            raise ValueError("Check bot token")
        _, response = sharing.request(
            f"https://api.telegram.org/bot{token}/getMe", b"", {}
        )
        return json.loads(response)["result"]["username"]
    _, response = sharing.request(
        "https://open.tiktokapis.com/v2/post/publish/creator_info/query/",
        b"{}",
        {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
    )
    data = json.loads(response).get("data")
    if not data or not data.get("privacy_level_options"):
        raise ValueError("Check video.publish permission")
    return data
