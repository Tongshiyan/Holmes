#!/usr/bin/env python3
"""
Lightweight localhost ONNX Probe Daemon for Holmes v35 (`127.0.0.1:18081`).
Preloads CLIP-L/336 W8A32 + DINOv2-L/392 W8A32 ONCE at container startup (~0.93s, ~1.1 GiB fixed RSS)
so every concurrent `holmes-investigate` request gets 0ms cold-start overhead and never duplicates RAM!
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import visual_probe as vp

_INFER_LOCK = threading.Lock()
_LOADED_MODELS: list[str] = []


class ProbeHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args):
        return

    def _send_json(self, status: int, obj: dict):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path in ("/healthz", "/readyz"):
            self._send_json(200, {"ok": True, "models": _LOADED_MODELS})
            return
        self._send_json(404, {"ok": False, "error": "not_found"})

    def do_POST(self):
        if self.path != "/infer":
            self._send_json(404, {"ok": False, "error": "not_found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            req = json.loads(raw.decode("utf-8"))
            img_path = req.get("img_path")
            heatmap_out = req.get("heatmap_out")
            if not img_path or not Path(img_path).is_file():
                self._send_json(400, {"available": False, "reason": "invalid_img_path"})
                return
            # Serialize CPU inference cleanly on 2-core pods so threads never thrash
            with _INFER_LOCK:
                res = vp.analyze_visual_probe(img_path, heatmap_out=heatmap_out, use_daemon=False)
            self._send_json(200, res)
        except Exception as e:
            self._send_json(500, {"available": False, "reason": f"{type(e).__name__}: {str(e)[:180]}"})


def main():
    host = os.environ.get("HOLMES_PROBE_HOST", "127.0.0.1")
    port = int(os.environ.get("HOLMES_PROBE_PORT", "18081"))
    t0 = time.perf_counter()
    global _LOADED_MODELS
    _LOADED_MODELS = vp.preload_sessions()
    print(f"[holmes-probe-server] preloaded {_LOADED_MODELS} in {time.perf_counter()-t0:.2f}s -> http://{host}:{port}", flush=True)
    srv = ThreadingHTTPServer((host, port), ProbeHandler)
    srv.serve_forever()


if __name__ == "__main__":
    main()
