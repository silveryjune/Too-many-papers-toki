#!/usr/bin/env python3
"""Play a TooManyPapers game with live Fish Audio voice.

Browsers block direct calls from a web page to api.fish.audio (CORS -> "Failed to fetch").
This tiny local server opens the game at http://localhost:8765 and forwards voice requests
to Fish Audio with your API key, so the key never goes into the browser or the HTML.

usage:
  set FISH_API_KEY=...        (Mac/Linux: export FISH_API_KEY=...)
  python serve.py game.html
"""
import json, os, pathlib, sys, threading, urllib.error, urllib.request, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = pathlib.Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8")).get("tts", {}) if (ROOT / "config.json").exists() else {}
API = os.environ.get("FISH_API_BASE", "https://api.fish.audio") + "/v1/tts"
PORT = int(os.environ.get("PORT", "8765"))


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: python serve.py game.html")
    page = pathlib.Path(sys.argv[1]).read_bytes()
    key = os.environ.get("FISH_API_KEY")
    if not key:
        sys.exit("FISH_API_KEY 환경변수를 먼저 설정하세요.")

    class H(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            pass

        def _send(self, code, body, ctype):
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path in ("/", "/index.html"):
                return self._send(200, page, "text/html; charset=utf-8")
            if self.path == "/tts/ping":
                return self._send(200, b'{"ok":true}', "application/json")
            self._send(404, b"not found", "text/plain")

        def do_POST(self):
            if self.path != "/tts":
                return self._send(404, b"not found", "text/plain")
            req = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
            body = {
                "text": req.get("text", ""),
                "reference_id": req.get("reference_id") or CFG.get("reference_id"),
                "format": "mp3", "mp3_bitrate": 128, "latency": "normal",
                "prosody": {"speed": req.get("speed") or CFG.get("speed", 1.0)},
            }
            up = urllib.request.Request(API, data=json.dumps(body).encode(), method="POST", headers={
                "Authorization": f"Bearer {key}", "Content-Type": "application/json",
                "model": CFG.get("model", "s3-pro")})
            try:
                with urllib.request.urlopen(up, timeout=120) as r:
                    self._send(200, r.read(), "audio/mpeg")
                print("voice:", body["text"][:40])
            except urllib.error.HTTPError as e:
                msg = e.read()[:400]
                print("Fish Audio error", e.code, msg.decode(errors="replace"))
                self._send(e.code, msg, "application/json")
            except Exception as e:
                print("Fish Audio error", e)
                self._send(502, json.dumps({"message": str(e)}).encode(), "application/json")

    srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
    url = f"http://localhost:{PORT}/"
    print(f"열기: {url}   (끝내려면 Ctrl+C)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
