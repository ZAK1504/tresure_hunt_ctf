"""Local preview server mimicking Vercel static + /api/verify."""

from __future__ import annotations

import json
import re
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT / "public"
ANSWERS_FILE = ROOT / "api" / "_answers.json"


def normalize(raw: str) -> str:
    cleaned = str(raw or "").strip().upper()
    match = re.match(r"^(?:CTF|FLAG)\{(.+)\}$", cleaned)
    return match.group(1).strip() if match else cleaned


class CTFHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PUBLIC_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_POST(self):
        if self.path != "/api/verify":
            self.send_error(404, "Not Found")
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = json.loads(self.rfile.read(length).decode("utf-8"))
        answers = json.loads(ANSWERS_FILE.read_text(encoding="utf-8"))

        entry = answers.get(body.get("id"))
        if not entry:
            payload = {"correct": False, "message": "Unknown challenge ID"}
            status = 404
        elif normalize(body.get("answer", "")) == normalize(entry["answer"]):
            payload = {"correct": True, "message": entry["clue_message"]}
            status = 200
        else:
            payload = {"correct": False, "message": "WRONG! Double-check your decoding and try again."}
            status = 200

        raw_out = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw_out)))
        self.end_headers()
        self.wfile.write(raw_out)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8000), CTFHandler)
    print("Serving CTF site at http://127.0.0.1:8000 (Ctrl+C to stop)")
    server.serve_forever()
