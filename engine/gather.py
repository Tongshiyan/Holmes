#!/usr/bin/env python3
"""Tool dispatcher invoked by tools.mjs via stdin/stdout JSON."""
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forensic_tools as ft


def main():
    req = json.loads(sys.stdin.read())
    name = req.get("name", "")
    args = req.get("args") or {}
    raw_img = os.environ["AIGC_IMAGE_PATH"]

    try:
        if name == "inspect_metadata_and_compression":
            out = ft.inspect_metadata_and_compression(raw_img)
        elif name == "scan_watermarks_and_ocr":
            out = ft.scan_watermarks_and_ocr(raw_img)
        elif name == "inspect_text_anomalies":
            out = ft.inspect_text_anomalies(raw_img)
        elif name == "inspect_face_and_boundary":
            out = ft.inspect_face_and_boundary(raw_img)
        elif name == "inspect_region":
            out = ft.inspect_region(
                raw_img,
                box=args.get("box"),
                zoom=args.get("zoom", 2.0),
                enhance=args.get("enhance", "none"),
                rotate=args.get("rotate", 0),
                flip_horizontal=bool(args.get("flip_horizontal", False)),
            )
        elif name == "read_panels":
            out = ft.read_panels(
                raw_img,
                layout=args.get("layout", "grid"),
                rotate=args.get("rotate", 0),
            )
        elif name in ("analyze_local_tamper_signals", "analyze_noise_and_frequency"):
            out = ft.analyze_local_tamper_signals(raw_img, box=args.get("box"))
        else:
            out = {"error": f"Unknown tool: {name}"}
    except Exception as e:
        out = {"error": f"{type(e).__name__}: {str(e)[:200]}"}

    sys.stdout.write(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
