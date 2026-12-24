"""Serve public/ the way Vercel does, for test_clean_urls.py only (localhost).

Clean path -> 200 with the mapped file; the mapped /site/...html path -> 301 back
to the clean path. Test scaffolding, not shipped.
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PUBLIC = ROOT / "public"
MAP = json.loads((ROOT / "tools" / "url-map.json").read_text(encoding="utf-8"))
REVERSE = {v: k for k, v in MAP.items()}


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in REVERSE:
            self.send_response(301)
            self.send_header("Location", REVERSE[path])
            self.end_headers()
            return
        if path in ("/site", "/site/"):
            self.send_response(301)
            self.send_header("Location", "/")
            self.end_headers()
            return
        if path == "/admin":
            self.send_response(404)
            self.end_headers()
            return
        if path == "/":
            self.send_response(200)
            self._send(PUBLIC / "site" / "index.html")
            return
        if path in MAP:
            self.send_response(200)
            self._send(PUBLIC / MAP[path].lstrip("/"))
            return
        target = PUBLIC / path.lstrip("/")
        if target.is_file():
            self.send_response(200)
            self._send(target)
            return
        self.send_response(404)
        self.end_headers()

    def _send(self, p: Path):
        body = p.read_bytes()
        ctype = "text/html; charset=utf-8"
        if p.suffix == ".xml":
            ctype = "application/xml"
        elif p.suffix == ".json":
            ctype = "application/json"
        elif p.suffix == ".txt":
            ctype = "text/plain"
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8932
    ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
