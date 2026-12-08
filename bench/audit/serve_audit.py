"""Serve the blind audit packet on 127.0.0.1 and accept labels from the page.

Tailscale serve fronts this with HTTPS on the tailnet. The server never serves
key.jsonl, and it rejects any (case_id, question) pair that is not in the key.
"""
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACKET = ROOT / "packet.html"
KEY = ROOT / "key.jsonl"
LABELS = ROOT / "labels.json"
BACKUPS = ROOT / "backups"
PORT = int(os.environ.get("AUDIT_PORT", "8451"))
MAX_BODY = 1_000_000


def load_keys() -> set[tuple[str, str]]:
    keys: set[tuple[str, str]] = set()
    with open(KEY, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            keys.add((row["case_id"], row["question"]))
    return keys


KEYS = load_keys()


class Handler(BaseHTTPRequestHandler):
    def _send(self, code: int, body: str, ctype: str = "application/json") -> None:
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html", "/packet.html"):
            self._send(200, PACKET.read_text(encoding="utf-8"), "text/html; charset=utf-8")
        elif self.path == "/health":
            self._send(200, json.dumps({"ok": True, "keys": len(KEYS)}))
        else:
            self._send(404, json.dumps({"error": "not found"}))

    def do_POST(self) -> None:
        if self.path != "/labels":
            self._send(404, json.dumps({"error": "not found"}))
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send(400, json.dumps({"error": "bad content length"}))
            return
        if length <= 0 or length > MAX_BODY:
            self._send(413, json.dumps({"error": "body empty or too large"}))
            return
        try:
            rows = json.loads(self.rfile.read(length))
        except json.JSONDecodeError:
            self._send(400, json.dumps({"error": "invalid json"}))
            return
        if not isinstance(rows, list):
            self._send(400, json.dumps({"error": "expected a list"}))
            return

        clean: list[dict] = []
        unknown = 0
        unlabeled = 0
        for row in rows:
            if not isinstance(row, dict):
                self._send(400, json.dumps({"error": "row is not an object"}))
                return
            key = (row.get("case_id"), row.get("question"))
            if key not in KEYS:
                unknown += 1
                continue
            label = row.get("label")
            if label is None:
                unlabeled += 1
            clean.append({"case_id": key[0], "question": key[1], "label": label})

        BACKUPS.mkdir(exist_ok=True)
        if LABELS.exists():
            stamp = time.strftime("%Y%m%d-%H%M%S")
            (BACKUPS / f"labels-{stamp}.json").write_text(
                LABELS.read_text(encoding="utf-8"), encoding="utf-8"
            )
        tmp = ROOT / "labels.json.tmp"
        tmp.write_text(json.dumps(clean, indent=2), encoding="utf-8")
        os.replace(tmp, LABELS)
        self._send(
            200,
            json.dumps(
                {
                    "ok": True,
                    "saved": len(clean),
                    "unknown": unknown,
                    "unlabeled": unlabeled,
                    "path": str(LABELS),
                }
            ),
        )


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    print(f"serving {PACKET} on http://127.0.0.1:{PORT}", flush=True)
    server.serve_forever()
