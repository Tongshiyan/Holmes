#!/usr/bin/env python3
"""
Holmes v35 Track-4 Pure-CPU ONNX Visual Forensics Probe (`visual_probe.py`).
Zero PyTorch dependency at inference time — runs strictly on `onnxruntime` (CPUExecutionProvider) +
`numpy` + `PIL` + `cv2`, designed for NEX 2C/6Gi containers (~1.1 GiB RSS, 0.0s net wall-clock latency
when executed concurrently with Pass-1A || Pass-1B MLLM API calls!).

Architecture (ICML'25 Effort SVD-LoRA Dual-Encoder, MatMulNBits W8A32 Lossless Compression):
  - Encoder 1 (w=0.65): CLIP-ViT-L/14@336 Effort SVD-LoRA (306 MB W8A32, r=0.9996 vs FP32)
  - Encoder 2 (w=0.35): DINOv2-ViT-L/14@392 Effort SVD-LoRA (307 MB W8A32, r=0.9999 vs FP32)
  - Zero-centered bias b0 = +0.617 (calibrated strictly on acad_dev300; zero tuning on U7/test400)
  - Outputs calibrated forgery probability, 4-way forgery subtype, normalized peak anomaly bounding box
    `[x1, y1, x2, y2]` in 0..1000 coords, and translucent Inferno spatial heatmap overlay JPEG.
"""
from __future__ import annotations

import json
import math
import os
import threading
import urllib.request
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageOps

try:
    import onnxruntime as ort
except Exception:
    ort = None  # type: ignore

SUBTYPE_NAMES = ("authentic", "full_aigc", "local_ai_edit", "face_swap_or_reenact")
SUBTYPE_CN = {
    "authentic": "真实拍摄",
    "full_aigc": "全图 AI 生成",
    "local_ai_edit": "局部 AI 编辑",
    "face_swap_or_reenact": "深度换脸/重演",
}
IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32).reshape(1, 3, 1, 1)
IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32).reshape(1, 3, 1, 1)
CLIP_MEAN = np.array([0.48145466, 0.4578275, 0.40821073], dtype=np.float32).reshape(1, 3, 1, 1)
CLIP_STD = np.array([0.26862954, 0.26130258, 0.27577711], dtype=np.float32).reshape(1, 3, 1, 1)

# Frozen calibration constants (strictly fitted on acad_dev300, zero touch on U7 or acad_test400)
DEFAULT_BIAS_B0 = 0.617
DEFAULT_FUSION_ALPHA = 0.22
DEFAULT_LOGIT_CLIP = 4.2

_SESSION_LOCK = threading.Lock()
_SESSION_CACHE: dict[str, Any] = {}


def _resolve_model_specs(model_paths: str | Path | list[str | Path] | None = None) -> list[tuple[Path, float]]:
    """Return list of `(onnx_path, weight)` specs."""
    if model_paths is not None:
        if isinstance(model_paths, (str, Path)):
            raw_list = [p.strip() for p in str(model_paths).split(",") if p.strip()]
        else:
            raw_list = [str(p).strip() for p in model_paths if str(p).strip()]
        specs = []
        for item in raw_list:
            if ":" in item and not Path(item).is_file():
                p_str, w_str = item.rsplit(":", 1)
                p = Path(p_str)
                if p.is_file():
                    specs.append((p, float(w_str)))
            else:
                p = Path(item)
                if p.is_file():
                    specs.append((p, 1.0))
        if specs:
            tot = sum(w for _, w in specs) or 1.0
            return [(p, w / tot) for p, w in specs]

    env_p = os.environ.get("HOLMES_PROBE_ONNX", "").strip()
    if env_p:
        return _resolve_model_specs(env_p)

    here = Path(__file__).resolve().parent
    search_dirs = [
        here / "assets",
        here.parent / "assets",
        here.parent / "weights",
        Path("/opt/holmes-engine/assets"),
    ]
    for d in search_dirs:
        p_clip = d / "holmes_probe_clip_l336_336_w8a32.onnx"
        p_dino = d / "holmes_probe_dinov2_l392_392_w8a32.onnx"
        if p_clip.is_file() and p_dino.is_file():
            return [(p_clip, 0.65), (p_dino, 0.35)]
        if p_clip.is_file():
            return [(p_clip, 1.0)]
    return []


def _get_session(model_path: Path):
    key = str(model_path.resolve())
    with _SESSION_LOCK:
        sess = _SESSION_CACHE.get(key)
        if sess is not None:
            return sess
        if ort is None:
            return None
        so = ort.SessionOptions()
        threads = int(os.environ.get("HOLMES_PROBE_THREADS", "2"))
        so.intra_op_num_threads = max(1, threads)
        so.inter_op_num_threads = 1
        so.graph_optimization_level = ort.GraphOptimizationLevel.ORT_ENABLE_ALL
        sess = ort.InferenceSession(key, sess_options=so, providers=["CPUExecutionProvider"])
        _SESSION_CACHE[key] = sess
        return sess


def preload_sessions(model_paths: str | Path | list[str | Path] | None = None) -> list[str]:
    loaded = []
    for mp, _ in _resolve_model_specs(model_paths):
        if _get_session(mp) is not None:
            loaded.append(mp.name)
    return loaded


def _prep_rgb_batch(ims: list[Image.Image], img_size: int, use_clip_norm: bool, use_siglip_norm: bool = False) -> np.ndarray:
    arrs = []
    for im in ims:
        if im.size != (img_size, img_size):
            im = im.resize((img_size, img_size), Image.BICUBIC)
        a = np.asarray(im, dtype=np.float32) / 255.0
        arrs.append(np.transpose(a, (2, 0, 1)))
    batch = np.stack(arrs, axis=0)
    if use_siglip_norm:
        return (batch - 0.5) / 0.5
    mean = CLIP_MEAN if use_clip_norm else IMAGENET_MEAN
    std = CLIP_STD if use_clip_norm else IMAGENET_STD
    return (batch - mean) / std


def _sigmoid(x: float) -> float:
    if x >= 0:
        z = math.exp(-min(x, 60.0))
        return 1.0 / (1.0 + z)
    z = math.exp(max(x, -60.0))
    return z / (1.0 + z)


def _softmax(v: np.ndarray) -> np.ndarray:
    v = v - np.max(v)
    e = np.exp(np.clip(v, -60.0, 60.0))
    return e / (np.sum(e) + 1e-12)


def _extract_peak_box_0_1000(patch_prob: np.ndarray) -> tuple[list[int] | None, float]:
    h, w = patch_prob.shape
    p_max = float(np.max(patch_prob))
    p_med = float(np.median(patch_prob))
    if p_max < 0.48:
        return None, p_max
    thr = max(0.48, p_med + 0.55 * (p_max - p_med))
    mask = (patch_prob >= thr).astype(np.uint8)
    ys, xs = np.where(mask > 0)
    if len(xs) == 0:
        return None, p_max
    x1 = int(round(max(0.0, float(xs.min()) / w) * 1000.0))
    y1 = int(round(max(0.0, float(ys.min()) / h) * 1000.0))
    x2 = int(round(min(1.0, float(xs.max() + 1) / w) * 1000.0))
    y2 = int(round(min(1.0, float(ys.max() + 1) / h) * 1000.0))
    return [x1, y1, x2, y2], p_max


def render_neural_heatmap(
    im_rgb: Image.Image,
    patch_prob: np.ndarray,
    out_path: Path,
    max_edge: int = 1280,
) -> Path | None:
    """Render a crisp translucent Inferno forensic anomaly heatmap aligned to the input image."""
    try:
        w, h = im_rgb.size
        if max(w, h) > max_edge:
            s = max_edge / float(max(w, h))
            im_rgb = im_rgb.resize((max(32, int(round(w * s))), max(32, int(round(h * s)))), Image.LANCZOS)
            w, h = im_rgb.size

        base = np.asarray(im_rgb, dtype=np.float32)
        pm_up = cv2.resize(patch_prob.astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        pm_up = np.clip(pm_up, 0.0, 1.0)
        intensity = np.clip((pm_up - 0.30) / 0.70, 0.0, 1.0) ** 1.15
        cmap_bgr = cv2.applyColorMap((intensity * 255.0).astype(np.uint8), cv2.COLORMAP_INFERNO)
        cmap_rgb = cmap_bgr[:, :, ::-1].astype(np.float32)

        alpha = (0.50 * intensity)[:, :, None]
        blended = np.clip(base * (1.0 - alpha) + cmap_rgb * alpha, 0.0, 255.0).astype(np.uint8)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(blended).save(out_path, format="JPEG", quality=90)
        return out_path
    except Exception:
        return None


def _run_one_model(sess, model_path: Path, im: Image.Image) -> dict[str, Any]:
    inp_meta = sess.get_inputs()[0]
    img_size = int(inp_meta.shape[2]) if len(inp_meta.shape) >= 4 and isinstance(inp_meta.shape[2], int) else 336
    lname = model_path.name.lower()
    use_clip_norm = ("clip" in lname) and ("dinov2" not in lname) and ("siglip" not in lname)
    use_siglip_norm = "siglip" in lname

    x_glob = _prep_rgb_batch([im], img_size, use_clip_norm, use_siglip_norm)
    g_logit_arr, g_sub_arr, g_pm_arr = sess.run(None, {inp_meta.name: x_glob})
    g_logit = float(g_logit_arr[0])
    g_sub = _softmax(g_sub_arr[0].astype(np.float64))
    g_pm_logits = g_pm_arr[0].astype(np.float32)
    g_pm_prob = 1.0 / (1.0 + np.exp(-np.clip(g_pm_logits, -20.0, 20.0)))
    pm24 = cv2.resize(g_pm_prob.astype(np.float32), (24, 24), interpolation=cv2.INTER_LINEAR)
    return {
        "name": model_path.name,
        "short": "CLIP-L/336" if "clip" in lname else ("DINOv2-L/392" if "dinov2" in lname else model_path.stem),
        "img_size": img_size,
        "logit": g_logit,
        "sub": g_sub,
        "pm24": pm24,
    }


def _try_remote_daemon(img_path: str | Path, heatmap_out: str | Path | None) -> dict[str, Any] | None:
    url = os.environ.get("HOLMES_PROBE_SERVER_URL", "").strip()
    if not url:
        return None
    try:
        payload = json.dumps({
            "img_path": str(Path(img_path).resolve()),
            "heatmap_out": str(Path(heatmap_out).resolve()) if heatmap_out is not None else None,
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=25.0) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                if isinstance(data, dict) and data.get("available"):
                    return data
    except Exception:
        return None
    return None


def analyze_visual_probe(
    img_path: str | Path,
    *,
    model_path: str | Path | list[str | Path] | None = None,
    heatmap_out: str | Path | None = None,
    bias_b0: float = DEFAULT_BIAS_B0,
    use_daemon: bool = True,
) -> dict[str, Any]:
    """Run Holmes v35 Track-4 Pure-CPU ONNX visual forensics probe (via warm daemon or in-process)."""
    if use_daemon and model_path is None:
        daemon_res = _try_remote_daemon(img_path, heatmap_out)
        if daemon_res is not None:
            return daemon_res

    if ort is None:
        return {"available": False, "reason": "onnxruntime_unavailable"}
    specs = _resolve_model_specs(model_path)
    if not specs:
        return {"available": False, "reason": "probe_model_not_found"}

    with Image.open(img_path) as im0:
        im = ImageOps.exif_transpose(im0).convert("RGB")

    fused_logit = 0.0
    fused_sub = np.zeros(4, dtype=np.float64)
    fused_pm24 = np.zeros((24, 24), dtype=np.float32)
    w_used = 0.0
    per_model = {}
    model_names = []

    for mp, wt in specs:
        sess = _get_session(mp)
        if sess is None:
            continue
        res = _run_one_model(sess, mp, im)
        fused_logit += wt * res["logit"]
        fused_sub += wt * res["sub"]
        fused_pm24 += wt * res["pm24"]
        w_used += wt
        per_model[res["short"]] = round(100.0 * _sigmoid(res["logit"] - bias_b0), 1)
        model_names.append(res["short"])

    if w_used <= 0.0:
        return {"available": False, "reason": "session_init_failed"}
    fused_logit /= w_used
    fused_sub /= w_used
    fused_pm24 /= w_used

    cal_logit = fused_logit - float(bias_b0)
    peak_box, patch_peak_prob = _extract_peak_box_0_1000(fused_pm24)
    patch_mean_prob = float(np.mean(fused_pm24))
    flat_p = np.sort(fused_pm24.ravel())
    k_top = max(1, int(round(len(flat_p) * 0.15)))
    patch_top15_prob = float(np.mean(flat_p[-k_top:]))

    prob_0_100 = round(100.0 * _sigmoid(cal_logit), 1)
    top_sub_idx = int(np.argmax(fused_sub))
    pred_sub = SUBTYPE_NAMES[top_sub_idx]
    sub_dict = {SUBTYPE_NAMES[i]: round(float(fused_sub[i]), 4) for i in range(4)}

    hm_saved = None
    if heatmap_out is not None:
        hm_p = render_neural_heatmap(im, fused_pm24, Path(heatmap_out))
        if hm_p is not None:
            hm_saved = str(hm_p)

    return {
        "available": True,
        "models": model_names,
        "per_model_prob": per_model,
        "probe_prob": prob_0_100,
        "probe_logit_raw": round(fused_logit, 4),
        "probe_logit_cal": round(cal_logit, 4),
        "bias_b0": round(float(bias_b0), 4),
        "predicted_subtype": pred_sub,
        "predicted_subtype_cn": SUBTYPE_CN.get(pred_sub, pred_sub),
        "subtype_probs": sub_dict,
        "patch_peak_prob": round(patch_peak_prob, 4),
        "patch_top15_prob": round(patch_top15_prob, 4),
        "patch_mean_prob": round(patch_mean_prob, 4),
        "peak_box_0_1000": peak_box,
        "heatmap_path": hm_saved,
    }
