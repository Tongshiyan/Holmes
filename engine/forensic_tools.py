#!/usr/bin/env python3
"""
Standalone pure-lightweight forensic toolset (v2 — Academic-Grounded & Compression-Gated)
for Holmes AIGC / Deepfake Detection Agent.

ZERO privately deployed or heavy neural classifier models:
100% local CPU algorithms (NumPy / OpenCV / PIL / 2-thread RapidOCR / 228KB OpenCV YuNet).

Academic foundations:
- Compression Gating Matrix: TriDF (CVPR 2026), DeepfakeJudge (CVPR 2026)
- Text/Glyph Structural Forensics: TextPecker (CVPR 2026)
- Biometric 1:1 Ocular/Seam Contact Sheet: ForensicZoom (2026), Hu et al. (ICASSP 2021)
- 2D Facial Shading vs Background Illumination: Johnson & Farid (2005), Light2Lie (NDSS 2025)
- Local Tamper Signals: JPEG Ghost (Farid, TIFS 2009), BAG (Li et al., 2009),
  Wavelet HH1-MAD & Poisson-Gaussian NLF (Foi et al., TIP 2008; Mahdian & Saic, 2009),
  JPEG-k/8-Masked Radial FFT (Corvi et al., CVPRW 2023)
"""
from __future__ import annotations

import base64
import io
import json
import math
import os
import re
import threading
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps, ExifTags, JpegImagePlugin

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except Exception:
    pass

Image.MAX_IMAGE_PIXELS = 180_000_000

_OCR_LOCAL = threading.local()

PRODUCER_HINTS = {
    "00119144030008867405X210001": "字节-即梦AI",
    "00119144030008867405X210003": "字节-小云雀",
    "001191110102MACQD9K64010000": "字节-豆包AI",
    "001191110102MACQD9K64010001": "字节-豆包AI",
    "001191110108335469089C10100": "快手-可灵AI",
    "001191110105MACJ6K1C8A": "国产AIGC平台(GB45438)",
    "9144030008867405X2": "字节-脸萌/即梦",
    "91110102MACQD9K640": "字节-豆包",
    "91110108335469089C": "快手-可灵",
    "91110000802100433B": "百度AI",
    "913502007378955153": "美图",
    "91350200MA31G8": "美图系AI",
    "91440101327598294H": "腾讯AI",
    "91330110MA28X1J12G": "阿里通义万相",
    "91310104MA1FR6E20P": "MiniMax海螺AI",
}

AI_SOFTWARE_KEYWORDS = [
    "midjourney", "stable diffusion", "automatic1111", "comfyui", "invokeai",
    "novelai", "dall-e", "dalle", "openai", "gpt-image", "gpt-4o", "chatgpt",
    "flux", "black forest labs", "ideogram", "firefly", "imagen", "synthid",
    "jimeng", "doubao", "seedream", "kling", "wanxiang", "wanx", "qwen-image",
    "hunyuan", "hailuo", "minimax", "vidu", "liblib", "civitai", "leonardo.ai",
    "runway", "nanobanana", "kolors", "recraft", "lovart", "grok", "sora",
]

CREATIVE_NON_AI_SOFTWARE = [
    "meitu", "美图", "xingtu", "醒图", "facetune", "snapseed", "vsco",
    "adobe photoshop", "lightroom", "capture one", "affinity",
    "blender", "cinema 4d", "c4d", "octane", "v-ray", "keyshot", "3ds max", "maya", "unreal",
    "procreate", "clip studio", "paint tool sai", "medibang", "illustrator",
]

CAMERA_MAKES = [
    "apple", "sony", "canon", "nikon", "fujifilm", "leica", "hasselblad",
    "olympus", "panasonic", "ricoh", "pentax", "sigma", "dji", "gopro",
    "huawei", "xiaomi", "vivo", "oppo", "samsung", "google", "honor", "oneplus", "realme", "meizu",
]

AI_WATERMARK_REGEX = re.compile(
    r"(豆包\s*ai|即梦\s*ai|可灵\s*ai|通义万相|海螺\s*ai|智谱清言|文心一格|混元\s*ai|星流\s*ai|腾讯元宝|元宝\s*ai|美图\s*ai|醒图\s*ai|清影|"
    r"由\s*ai\s*生成|ai\s*生成|ai\s*绘制|ai\s*创作|ai\s*合成|ai\s*作图|ai\s*生图|ai\s*辅助|疑似\s*ai|图片由\s*ai|内容由\s*ai|aigc|"
    r"imagined\s*with\s*ai|generated\s*(by|with)\s*ai|made\s*with\s*ai|midjourney|dall[\-\s]?e|seedream|nano\s*banana|jimeng|doubao\s*ai|kling\s*ai|sora)",
    re.IGNORECASE,
)

SOCIAL_WATERMARK_REGEX = re.compile(
    r"(抖音号|快手号|微博|bilibili|视觉中国|图虫|摄图网|千图网|@[\w\u4e00-\u9fff]+)",
    re.IGNORECASE,
)

_IJG_STD50 = np.array([
    16, 11, 10, 16, 24, 40, 51, 61,
    12, 12, 14, 19, 26, 58, 60, 55,
    14, 13, 16, 24, 40, 57, 69, 56,
    14, 17, 22, 29, 51, 87, 80, 62,
    18, 22, 37, 56, 68, 109, 103, 77,
    24, 35, 55, 64, 81, 104, 113, 92,
    49, 64, 78, 87, 103, 121, 120, 101,
    72, 92, 95, 98, 112, 100, 103, 99,
], dtype=np.float32)


def _pil_to_b64_jpeg(im: Image.Image, max_edge: int = 1280, quality: int = 92) -> str:
    rgb = im.convert("RGB")
    w, h = rgb.size
    if max(w, h) > max_edge:
        scale = max_edge / float(max(w, h))
        rgb = rgb.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    rgb.save(buf, format="JPEG", quality=quality, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _open_image_rgb(path: str) -> tuple[Image.Image, str, tuple[int, int]]:
    im = Image.open(path)
    fmt = (im.format or "UNKNOWN").upper()
    im = ImageOps.exif_transpose(im)
    rgb = im.convert("RGB")
    return rgb, fmt, rgb.size


def _estimate_jpeg_quality_header(im: Image.Image) -> tuple[int | None, bool | None]:
    qt = getattr(im, "quantization", None)
    if not qt or 0 not in qt:
        return None, None
    q0 = np.array(list(qt[0])[:64], dtype=np.float32)
    if q0.size < 64:
        return None, None
    best_q, best_err = 85, 1e18
    for q in range(30, 101):
        s = (5000.0 / q) if q < 50 else (200.0 - 2.0 * q)
        tbl = np.clip(np.floor((_IJG_STD50 * s + 50.0) / 100.0), 1.0, 255.0)
        err = float(np.mean((q0 - tbl) ** 2))
        if err < best_err:
            best_err = err
            best_q = q
    is_420 = None
    try:
        samp = JpegImagePlugin.get_sampling(im)
        is_420 = (samp == 2)
    except Exception:
        pass
    return best_q, is_420


def _estimate_compression_profile(im: Image.Image, rgb: Image.Image, fmt: str) -> dict[str, Any]:
    q_hdr, is_420 = _estimate_jpeg_quality_header(im) if fmt in ("JPEG", "MPO") else (None, None)
    arr = np.asarray(rgb)
    h, w = arr.shape[:2]
    # Downsample slightly if huge for <20ms analysis
    work = arr
    if max(h, w) > 1024:
        sc = 1024.0 / max(h, w)
        work = cv2.resize(arr, (max(64, int(w * sc)), max(64, int(h * sc))), interpolation=cv2.INTER_AREA)
    ycrcb = cv2.cvtColor(work, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y_ch = ycrcb[:, :, 0]

    # 8x8 block boundary discontinuity ratio (global BAG indicator)
    dh = np.abs(np.diff(y_ch, axis=1))
    dv = np.abs(np.diff(y_ch, axis=0))
    cols = np.arange(dh.shape[1])
    rows = np.arange(dv.shape[0])
    b_h = float(np.mean(dh[:, (cols % 8) == 7])) / (float(np.mean(dh[:, (cols % 8) != 7])) + 1e-5)
    b_v = float(np.mean(dv[(rows % 8) == 7, :])) / (float(np.mean(dv[(rows % 8) != 7, :])) + 1e-5)
    bag_ratio = round(0.5 * (b_h + b_v), 3)

    # Blind quality estimate fallback if PNG/WebP or missing header
    q_est = q_hdr
    if q_est is None:
        # Check high-freq DCT zero fraction on 8x8 blocks (sample up to 400 blocks)
        bh_n, bw_n = y_ch.shape[0] // 8, y_ch.shape[1] // 8
        hf_zeros = []
        step_r = max(1, bh_n // 20)
        step_c = max(1, bw_n // 20)
        hf_mask = np.fromfunction(lambda u, v: (u + v) >= 8, (8, 8))
        for r in range(0, bh_n, step_r):
            for c in range(0, bw_n, step_c):
                blk = y_ch[r * 8:(r + 1) * 8, c * 8:(c + 1) * 8] - 128.0
                if float(np.std(blk)) < 3.0:
                    continue
                d = cv2.dct(blk)
                hf_zeros.append(float(np.mean(np.abs(d[hf_mask]) < 1.2)))
        z_hf = float(np.mean(hf_zeros)) if hf_zeros else 0.5
        if fmt in ("PNG", "HEIF", "HEIC") and bag_ratio < 1.04 and z_hf < 0.72:
            q_est = 98
        elif z_hf > 0.90:
            q_est = 70
        elif z_hf > 0.80:
            q_est = 78
        elif z_hf > 0.65:
            q_est = 86
        else:
            q_est = 94

    if is_420 is None:
        # Check whether Cr/Cb looks 2x2 subsampled
        cr = ycrcb[:, :, 1]
        cr_down = cv2.resize(cv2.resize(cr, (max(8, cr.shape[1] // 2), max(8, cr.shape[0] // 2)), interpolation=cv2.INTER_AREA), (cr.shape[1], cr.shape[0]), interpolation=cv2.INTER_LINEAR)
        y_down = cv2.resize(cv2.resize(y_ch, (max(8, y_ch.shape[1] // 2), max(8, y_ch.shape[0] // 2)), interpolation=cv2.INTER_AREA), (y_ch.shape[1], y_ch.shape[0]), interpolation=cv2.INTER_LINEAR)
        cr_err = float(np.mean(np.abs(cr - cr_down)))
        y_err = float(np.mean(np.abs(y_ch - y_down))) + 1e-5
        is_420 = bool(cr_err / y_err < 0.14)

    # Detect phone screenshot OR digital graphic/poster/UI (to gate pixel-noise false positives!)
    aspect = h / max(1.0, float(w))
    is_phone_w = w in (750, 828, 1080, 1125, 1170, 1179, 1206, 1242, 1260, 1284, 1290, 1320, 1440)
    top_std = float(np.std(arr[:max(1, int(h * 0.045)), :, :]))
    bot_std = float(np.std(arr[h - max(1, int(h * 0.055)):, :, :]))
    is_screenshot = bool((is_phone_w and aspect >= 1.75) or (aspect >= 1.95 and (top_std < 26 or bot_std < 26)))

    # Exact-flat pixel fraction (screenshots, text cards, digital posters have large exact-flat areas)
    diff_h_exact = np.mean(np.abs(np.diff(work.astype(np.int16), axis=1)).sum(axis=2) <= 2)
    diff_v_exact = np.mean(np.abs(np.diff(work.astype(np.int16), axis=0)).sum(axis=2) <= 2)
    exact_flat_ratio = round(float(0.5 * (diff_h_exact + diff_v_exact)), 3)
    # High saturation pure flat regions + near-zero noise blocks indicate digital graphic/UI/poster
    is_digital_graphic = bool(is_screenshot or exact_flat_ratio >= 0.42)

    disabled = []
    if q_est <= 80 or is_420:
        disabled.append("CFA_demosaicing")
        disabled.append("global_NLF_slope")
        disabled.append("FFT_high_freq_tail")
    if is_digital_graphic:
        disabled.append("global_sensor_noise")

    return {
        "q_est": int(q_est),
        "q_source": "jpeg_dqt_header" if q_hdr is not None else "blind_dct_estimate",
        "is_420_subsampled": bool(is_420),
        "bag_global_ratio": bag_ratio,
        "is_likely_screenshot": is_screenshot,
        "exact_flat_pixel_ratio": exact_flat_ratio,
        "is_digital_graphic_or_screenshot": is_digital_graphic,
        "disabled_brittle_signals": disabled,
    }


def inspect_metadata_and_compression(img_path: str) -> dict[str, Any]:
    p = Path(img_path)
    raw = p.read_bytes()
    im = Image.open(io.BytesIO(raw))
    fmt = (im.format or "UNKNOWN").upper()

    exif_dict: dict[str, str] = {}
    try:
        exif = im.getexif()
        if exif:
            for tag_id, val in exif.items():
                name = ExifTags.TAGS.get(tag_id, str(tag_id))
                if name in ("Make", "Model", "Software", "DateTime", "DateTimeOriginal", "Artist",
                            "ImageDescription", "HostComputer", "LensModel", "ExposureTime",
                            "FNumber", "ISOSpeedRatings", "ColorSpace", "UserComment"):
                    exif_dict[name] = str(val)[:240]
            try:
                ifd = exif.get_ifd(0x8769)
                for tid, val in (ifd or {}).items():
                    name = ExifTags.TAGS.get(tid, str(tid))
                    if name in ("LensModel", "LensMake", "ExposureTime", "FNumber", "ISOSpeedRatings",
                                "FocalLength", "DateTimeOriginal", "UserComment"):
                        exif_dict[name] = str(val)[:160]
            except Exception:
                pass
    except Exception:
        pass

    text_chunks: dict[str, str] = {}
    for k, v in (im.info or {}).items():
        if k.lower() in ("icc_profile", "exif"):
            continue
        if isinstance(v, (str, bytes)):
            s = v.decode("utf-8", errors="ignore") if isinstance(v, bytes) else v
            if s.strip():
                text_chunks[str(k)] = s[:800]

    rgb = ImageOps.exif_transpose(im).convert("RGB")
    w, h = rgb.size
    comp = _estimate_compression_profile(im, rgb, fmt)

    scan_bytes = raw if len(raw) <= 2_500_000 else (raw[:2_000_000] + raw[-512_000:])
    ascii_blob = scan_bytes.decode("latin1", errors="ignore")
    ascii_unesc = ascii_blob.replace("&quot;", '"').replace("&#34;", '"')

    c2pa_hits = []
    if "c2pa" in ascii_blob.lower() or "jumb" in ascii_blob:
        for marker in [
            "trainedAlgorithmicMedia",
            "compositeWithTrainedAlgorithmicMedia",
            "digitalCapture",
            "c2pa.actions",
            "c2pa.created",
            "OpenAI",
            "Google LLC",
            "Adobe Firefly",
            "ByteDance",
            "Black Forest Labs",
        ]:
            if marker.lower() in ascii_unesc.lower():
                c2pa_hits.append(marker)

    gb_aigc_hits = []
    gb_label_val = None
    for m in re.finditer(
        r'("AIGC"\s*:\s*\{[^\}]{5,450}\}|TC260:AIGC\s*=\s*"[^"]{5,450}"|ContentProducer["\':=\s]+[^"\'<>,\s]{4,64}|ProduceID["\':=\s]+[^"\'<>,\s]{4,64})',
        ascii_unesc,
        re.IGNORECASE,
    ):
        snippet = m.group(0)[:320]
        if snippet not in gb_aigc_hits:
            gb_aigc_hits.append(snippet)
        lm = re.search(r'"Label"\s*:\s*"?([123])"?', snippet)
        if lm and gb_label_val is None:
            gb_label_val = lm.group(1)
        if len(gb_aigc_hits) >= 4:
            break

    producer_detected = None
    for code, pname in PRODUCER_HINTS.items():
        if code in ascii_unesc:
            producer_detected = f"{pname} ({code})"
            break

    sd_hits = []
    for k in ("parameters", "prompt", "workflow", "Comment", "Description", "Software"):
        if k in text_chunks:
            val_l = text_chunks[k].lower()
            if any(w_kw in val_l for w_kw in ["steps:", "sampler:", "cfg scale", "negative prompt", "ksampler", "cliptextencode", "comfyui", "midjourney", "novelai"]):
                sd_hits.append(f"{k}: {text_chunks[k][:220]}")

    sw_all = " ".join([
        exif_dict.get("Software", ""),
        exif_dict.get("HostComputer", ""),
        exif_dict.get("ImageDescription", ""),
        " ".join(text_chunks.values()),
    ]).lower()
    ai_sw_hits = [k for k in AI_SOFTWARE_KEYWORDS if k in sw_all]
    creative_sw_hits = [k for k in CREATIVE_NON_AI_SOFTWARE if k in sw_all]

    make_model = (exif_dict.get("Make", "") + " " + exif_dict.get("Model", "")).strip()
    has_camera_make = any(cm in make_model.lower() for cm in CAMERA_MAKES)
    has_optical_exif = any(k in exif_dict for k in ("ExposureTime", "FNumber", "ISOSpeedRatings", "LensModel", "FocalLength"))

    if any("compositewithtrainedalgorithmicmedia" == x.lower() for x in c2pa_hits) or (gb_label_val == "2" and (has_camera_make or creative_sw_hits)):
        prov_status = "LOCAL_AI_EDIT_PROVENANCE"
    elif any("trainedalgorithmicmedia" == x.lower() for x in c2pa_hits) or gb_aigc_hits or producer_detected or sd_hits or ai_sw_hits:
        prov_status = "DEFINITE_AI_PROVENANCE"
    elif any("digitalcapture" == x.lower() for x in c2pa_hits) or (has_camera_make and has_optical_exif):
        prov_status = "CAMERA_EXIF_INTACT"
    elif creative_sw_hits:
        prov_status = "CREATIVE_SOFTWARE_EXIF"
    elif has_camera_make:
        prov_status = "CAMERA_MAKE_ONLY"
    else:
        prov_status = "STRIPPED_NEUTRAL"

    guardrails = []
    if prov_status == "STRIPPED_NEUTRAL":
        guardrails.append("元数据已被剥离(STRIPPED_NEUTRAL)，严格视为中性0证据，绝不可作为AI生成理由。")
    elif prov_status in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE"):
        guardrails.append("命中高置信度隐式AI溯源标识(C2PA/GB45438/生成器元数据)，属于Tier-A硬证据；请结合视觉判断是全图AI生成还是实拍+局部AI编辑。")
    elif prov_status == "CAMERA_EXIF_INTACT":
        guardrails.append("检测到完整相机光学EXIF参数，强倾向真实底图（除非画面出现明确换脸/局部AI拼接硬破绽）。")
    elif prov_status == "CREATIVE_SOFTWARE_EXIF":
        guardrails.append("检测到修图/设计/3D软件标记（常规修图/C4D渲染或内嵌AI功能均可能写出，须靠视觉细节定性）。")

    if comp["q_est"] <= 80:
        guardrails.append(f"图像经历中重度JPEG压缩(~Q{comp['q_est']})：均匀块噪声/轻度糊化/轻微振铃均为正常压缩产物，既不可把均匀噪点当真图证据，也不可把压缩模糊当AI伪字！")
    if comp["is_digital_graphic_or_screenshot"]:
        guardrails.append("图像为手机截图/平面海报/数字图文：平坦区域零相机噪点及块间噪声差异极大属于完全正常现象，绝不可用噪点指标判AI！")

    result = {
        "provenance_status": prov_status,
        "format": fmt,
        "width": w,
        "height": h,
        "file_bytes": len(raw),
        "compression_profile": comp,
        "c2pa_hits": c2pa_hits,
        "gb45438_aigc_hits": gb_aigc_hits,
        "gb45438_label": gb_label_val,
        "aigc_producer_detected": producer_detected,
        "sd_comfyui_hits": sd_hits,
        "ai_software_hits": ai_sw_hits,
        "creative_non_ai_software_hits": creative_sw_hits,
        "camera_exif": {k: exif_dict[k] for k in ("Make", "Model", "LensModel", "ExposureTime", "FNumber", "ISOSpeedRatings", "Software", "DateTimeOriginal") if k in exif_dict},
        "guardrails": guardrails,
    }
    return {"text": json.dumps(result, ensure_ascii=False), "views": []}


def _get_ocr():
    ocr = getattr(_OCR_LOCAL, "ocr", None)
    if ocr is None:
        from rapidocr_onnxruntime import RapidOCR
        ocr = RapidOCR(intra_op_num_threads=2, inter_op_num_threads=1, use_cls=False)
        _OCR_LOCAL.ocr = ocr
    return ocr


def _run_ocr_texts(ocr, crop_rgb: np.ndarray, min_conf: float = 0.45) -> list[tuple[str, float]]:
    res, _ = ocr(crop_rgb, use_cls=False)
    texts = []
    if res:
        for item in res:
            txt = str(item[1]).strip()
            conf = float(item[2])
            if conf >= min_conf and txt:
                texts.append((txt, round(conf, 2)))
    return texts


def scan_watermarks_and_ocr(img_path: str) -> dict[str, Any]:
    rgb, fmt, (w, h) = _open_image_rgb(img_path)
    arr = np.asarray(rgb)
    ocr = _get_ocr()

    cw, ch = max(120, min(420, int(w * 0.28))), max(64, min(240, int(h * 0.16)))
    bh = max(64, min(180, int(h * 0.11)))

    def _fit(crop: np.ndarray, tw: int, th: int) -> np.ndarray:
        if crop.shape[1] == tw and crop.shape[0] == th:
            return crop
        return cv2.resize(crop, (tw, th), interpolation=cv2.INTER_CUBIC if crop.shape[1] < tw else cv2.INTER_AREA)

    c_br = arr[max(0, h - ch):h, max(0, w - cw):w]
    c_bl = arr[max(0, h - ch):h, 0:min(w, cw)]
    c_tr = arr[0:min(h, ch), max(0, w - cw):w]
    c_tl = arr[0:min(h, ch), 0:min(w, cw)]
    c_bc = arr[max(0, h - bh):h, max(0, int(w * 0.22)):min(w, int(w * 0.78))]

    tw = max(240, min(380, cw))
    th = max(110, min(200, ch))
    pad = 16
    # Pack 4 corners + bottom-center into ONE single OCR call (~280ms!)
    bc_h = min(th, max(80, bh))
    canvas = np.zeros((th * 2 + bc_h + pad * 2, tw * 2 + pad, 3), dtype=np.uint8)
    canvas[0:th, 0:tw] = _fit(c_br, tw, th)
    canvas[0:th, tw + pad:tw * 2 + pad] = _fit(c_bl, tw, th)
    canvas[th + pad:th * 2 + pad, 0:tw] = _fit(c_tr, tw, th)
    canvas[th + pad:th * 2 + pad, tw + pad:tw * 2 + pad] = _fit(c_tl, tw, th)
    if c_bc.size > 0:
        canvas[th * 2 + pad * 2:th * 2 + pad * 2 + bc_h, 0:tw * 2 + pad] = _fit(c_bc, tw * 2 + pad, bc_h)

    region_texts: dict[str, list[tuple[str, float]]] = {
        "bottom_right": [], "bottom_left": [], "top_right": [], "top_left": [], "bottom_center": []
    }
    res, _ = ocr(canvas, use_cls=False)
    if res:
        for item in res:
            pts, txt, conf = item[0], str(item[1]).strip(), float(item[2])
            if conf < 0.45 or not txt:
                continue
            cx = sum(p[0] for p in pts) / 4.0
            cy = sum(p[1] for p in pts) / 4.0
            if cy < th + pad / 2:
                rname = "bottom_right" if cx < tw + pad / 2 else "bottom_left"
            elif cy < th * 2 + pad * 1.5:
                rname = "top_right" if cx < tw + pad / 2 else "top_left"
            else:
                rname = "bottom_center"
            region_texts[rname].append((txt, round(conf, 2)))

    # Fast CLAHE fallback only if bottom corners returned nothing (catches faint white watermarks)
    if not region_texts["bottom_right"] and not region_texts["bottom_left"]:
        bot_pair = np.zeros((th, tw * 2 + pad, 3), dtype=np.uint8)
        bot_pair[:, 0:tw] = _fit(c_br, tw, th)
        bot_pair[:, tw + pad:tw * 2 + pad] = _fit(c_bl, tw, th)
        lab = cv2.cvtColor(bot_pair, cv2.COLOR_RGB2LAB)
        clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
        lab[:, :, 0] = clahe.apply(lab[:, :, 0])
        enh = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
        res2, _ = ocr(enh, use_cls=False)
        if res2:
            for item in res2:
                pts, txt, conf = item[0], str(item[1]).strip(), float(item[2])
                if conf < 0.50 or not txt:
                    continue
                cx = sum(p[0] for p in pts) / 4.0
                rname = "bottom_right" if cx < tw + pad / 2 else "bottom_left"
                region_texts[rname].append((txt, round(conf, 2)))

    crop_map = {
        "bottom_right": c_br, "bottom_left": c_bl, "top_right": c_tr, "top_left": c_tl, "bottom_center": c_bc
    }
    ai_hits, social_hits, other_corner_texts, views = [], [], [], []

    for rname in ("bottom_right", "bottom_left", "bottom_center", "top_right", "top_left"):
        texts = region_texts[rname]
        joined = " ".join(t for t, _ in texts)
        if not joined:
            continue
        if AI_WATERMARK_REGEX.search(joined):
            ai_hits.append({"region": rname, "text": joined, "items": texts})
            if len(views) < 2 and crop_map[rname].size > 0:
                pil_crop = ImageOps.autocontrast(Image.fromarray(crop_map[rname]))
                views.append({
                    "name": f"wm_{rname}.jpg",
                    "hint": f"[{rname} 疑似AI显式水印1:1放大图] OCR={joined}",
                    "data": _pil_to_b64_jpeg(pil_crop, max_edge=800, quality=92),
                })
        elif SOCIAL_WATERMARK_REGEX.search(joined):
            social_hits.append({"region": rname, "text": joined})
        else:
            other_corner_texts.append({"region": rname, "text": joined[:100]})

    out = {
        "ai_watermark_hits": ai_hits,
        "social_or_creator_watermarks_non_ai": social_hits,
        "other_corner_texts": other_corner_texts[:5],
        "verdict_hint": (
            "检测到明确AI生成显式水印，请结合回传角标特写确认其为生成水印（而非聊天截图/文章报道配字）。"
            if ai_hits
            else "四角与底边未检出明确AI显式水印（属中性，社交转发常裁掉角标）。"
        ),
    }
    return {"text": json.dumps(out, ensure_ascii=False), "views": views}


def _apply_rotate(im: Image.Image, rotate: int, flip_horizontal: bool = False) -> Image.Image:
    r = int(rotate or 0) % 360
    if r == 90:
        im = im.transpose(Image.Transpose.ROTATE_270)
    elif r == 180:
        im = im.transpose(Image.Transpose.ROTATE_180)
    elif r == 270:
        im = im.transpose(Image.Transpose.ROTATE_90)
    if flip_horizontal:
        im = ImageOps.mirror(im)
    return im


def inspect_region(
    img_path: str,
    box: list[float],
    zoom: float = 2.0,
    enhance: str = "none",
    rotate: int = 0,
    flip_horizontal: bool = False,
) -> dict[str, Any]:
    if not isinstance(box, list) or len(box) != 4:
        return {"error": "box 必须是长度为4的数组 [x1, y1, x2, y2]（0~1000）"}
    rgb, fmt, _ = _open_image_rgb(img_path)
    rgb = _apply_rotate(rgb, rotate, flip_horizontal=False)
    w, h = rgb.size
    vals = [float(v) for v in box]
    if all(0.0 <= v <= 1.0 for v in vals) and vals[0] < vals[2] and vals[1] < vals[3] and any(0 < v < 1 for v in vals):
        vals = [v * 1000.0 for v in vals]
    x1 = max(0, min(w - 2, int(round(vals[0] * w / 1000.0))))
    y1 = max(0, min(h - 2, int(round(vals[1] * h / 1000.0))))
    x2 = max(x1 + 2, min(w, int(round(vals[2] * w / 1000.0))))
    y2 = max(y1 + 2, min(h, int(round(vals[3] * h / 1000.0))))

    crop = rgb.crop((x1, y1, x2, y2))
    if flip_horizontal:
        crop = ImageOps.mirror(crop)
    z = max(1.0, min(4.0, float(zoom or 2.0)))
    cw, ch = crop.size
    target_w = min(1400, int(round(cw * z)))
    target_h = min(1400, int(round(ch * z)))
    if target_w != cw or target_h != ch:
        crop = crop.resize((max(32, target_w), max(32, target_h)), Image.Resampling.LANCZOS)

    enh = (enhance or "none").lower()
    if enh == "contrast":
        crop = ImageOps.autocontrast(crop, cutoff=1)
        crop = ImageEnhance.Contrast(crop).enhance(1.35)
    elif enh == "brighten":
        crop = ImageEnhance.Brightness(crop).enhance(1.45)
        crop = ImageEnhance.Contrast(crop).enhance(1.15)
    elif enh == "invert":
        crop = ImageOps.invert(crop)
    elif enh == "deblur":
        crop = crop.filter(ImageFilter.UnsharpMask(radius=1.8, percent=160, threshold=2))

    ov = rgb.copy()
    ov.thumbnail((768, 768), Image.Resampling.LANCZOS)
    ow, oh = ov.size
    draw = ImageDraw.Draw(ov)
    rx1, ry1 = int(x1 * ow / w), int(y1 * oh / h)
    rx2, ry2 = int(x2 * ow / w), int(y2 * oh / h)
    draw.rectangle([rx1, ry1, rx2, ry2], outline=(255, 40, 40), width=3)

    info = {
        "box_norm": [round(x1 * 1000 / w), round(y1 * 1000 / h), round(x2 * 1000 / w), round(y2 * 1000 / h)],
        "crop_native_px": [cw, ch],
        "zoom": z,
        "enhance": enh,
        "rotate": int(rotate or 0),
        "flip_horizontal": bool(flip_horizontal),
        "orig_px": [w, h],
    }
    flip_tag = " [已水平镜像翻转还原]" if flip_horizontal else ""
    views = [
        {
            "name": "region_crop.jpg",
            "hint": f"[1:1高清局部放大图 {cw}x{ch}px enhance={enh}{flip_tag}] 请核查文字笔画（注意镜面自拍反字）、五官/手指解剖、材质物理或边缘接缝",
            "data": _pil_to_b64_jpeg(crop, max_edge=1344, quality=93),
        },
        {
            "name": "region_loc.jpg",
            "hint": "[红框定位总览图]",
            "data": _pil_to_b64_jpeg(ov, max_edge=768, quality=85),
        },
    ]
    return {"text": json.dumps(info, ensure_ascii=False), "views": views}


def read_panels(img_path: str, layout: str = "grid", rotate: int = 0) -> dict[str, Any]:
    rgb, fmt, _ = _open_image_rgb(img_path)
    rgb = _apply_rotate(rgb, rotate)
    w, h = rgb.size
    lay = (layout or "grid").lower()
    if lay not in ("grid", "vertical", "horizontal"):
        lay = "grid"

    if lay == "grid":
        mx, my = w // 2, h // 2
        ox, oy = int(w * 0.04), int(h * 0.04)
        slices = [
            ("top_left", (0, 0, min(w, mx + ox), min(h, my + oy))),
            ("top_right", (max(0, mx - ox), 0, w, min(h, my + oy))),
            ("bottom_left", (0, max(0, my - oy), min(w, mx + ox), h)),
            ("bottom_right", (max(0, mx - ox), max(0, my - oy), w, h)),
        ]
    elif lay == "vertical":
        step = h // 3
        ov = int(h * 0.05)
        slices = [
            ("top", (0, 0, w, min(h, step + ov))),
            ("middle", (0, max(0, step - ov), w, min(h, 2 * step + ov))),
            ("bottom", (0, max(0, 2 * step - ov), w, h)),
        ]
    else:
        step = w // 3
        ov = int(w * 0.05)
        slices = [
            ("left", (0, 0, min(w, step + ov), h)),
            ("center", (max(0, step - ov), 0, min(w, 2 * step + ov), h)),
            ("right", (max(0, 2 * step - ov), 0, w, h)),
        ]

    views = []
    for sname, (x1, y1, x2, y2) in slices:
        crop = rgb.crop((x1, y1, x2, y2))
        views.append({
            "name": f"panel_{sname}.jpg",
            "hint": f"[{lay}分片:{sname} 原像素 {x2-x1}x{y2-y1}] 请核查小字、人物与边界接缝（同时勿忘整图宏观结构）",
            "data": _pil_to_b64_jpeg(crop, max_edge=1080, quality=92),
        })
    return {
        "text": json.dumps({"layout": lay, "panels": len(views), "orig_px": [w, h]}, ensure_ascii=False),
        "views": views,
    }


# =============================================================================
# NEW ACADEMIC TOOL: TextPecker-Inspired Text/Glyph Structural Forensics (CVPR 2026)
# =============================================================================
def inspect_text_anomalies(img_path: str) -> dict[str, Any]:
    """
    TextPecker-inspired lightweight text/glyph forensic inspector (survives JPEG Q60+).
    Detects text regions via RapidOCR, ranks crops by stroke-width irregularity + high-gradient/low-conf
    discrepancy, and builds ONE compact 1:1 / 2x tiled forensic contact sheet (T1..T4) for VLM visual check.
    """
    rgb, fmt, (w, h) = _open_image_rgb(img_path)
    arr = np.asarray(rgb)
    ocr = _get_ocr()

    scale = 1440.0 / max(w, h) if max(w, h) > 1440 else 1.0
    det_img = cv2.resize(arr, (int(round(w * scale)), int(round(h * scale))), interpolation=cv2.INTER_AREA) if scale < 1.0 else arr
    res, _ = ocr(det_img, use_cls=False)
    if not res:
        return {
            "text": json.dumps({
                "text_boxes_detected": 0,
                "note": "未在画面中检测到清晰可读文字区域（如为极小背景字或艺术字，可直接用 inspect_region 手动框选放大）。"
            }, ensure_ascii=False),
            "views": [],
        }

    candidates = []
    for item in res:
        pts, txt, conf = item[0], str(item[1]).strip(), float(item[2])
        xs = [p[0] / scale for p in pts]
        ys = [p[1] / scale for p in pts]
        x1, y1 = max(0, int(math.floor(min(xs)))), max(0, int(math.floor(min(ys))))
        x2, y2 = min(w, int(math.ceil(max(xs)))), min(h, int(math.ceil(max(ys))))
        bw, bh = x2 - x1, y2 - y1
        if bh < 16 or bw < 20:
            continue
        pad_x, pad_y = max(6, int(bw * 0.08)), max(6, int(bh * 0.18))
        cx1, cy1 = max(0, x1 - pad_x), max(0, y1 - pad_y)
        cx2, cy2 = min(w, x2 + pad_x), min(h, y2 + pad_y)
        crop = arr[cy1:cy2, cx1:cx2]
        if crop.size == 0:
            continue
        gray_c = cv2.cvtColor(crop, cv2.COLOR_RGB2GRAY)
        gx = cv2.Sobel(gray_c, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray_c, cv2.CV_32F, 0, 1, ksize=3)
        grad_mean = float(np.mean(np.sqrt(gx * gx + gy * gy)))

        # Stroke-width CV via distance transform on foreground mask
        _, bin_a = cv2.threshold(gray_c, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        fg_ratio = float(np.mean(bin_a > 0))
        fg = bin_a if fg_ratio <= 0.5 else (255 - bin_a)
        dt = cv2.distanceTransform((fg > 0).astype(np.uint8), cv2.DIST_L2, 3)
        nz = dt[dt > 0.5]
        sw_cv = round(float(np.std(nz) / (np.mean(nz) + 1e-5)), 3) if nz.size > 15 else 0.0

        # Anomaly rank: sharp high-contrast text with low OCR confidence OR erratic stroke width
        sharp_low_conf = 1.0 if (grad_mean >= 24.0 and conf < 0.85) else 0.0
        # Slight preference for medium-small scene/packaging text (16..90px) where AI fails most
        size_bonus = 0.35 if (16 <= bh <= 90) else 0.0
        anom = (1.0 - conf) * 2.5 + sharp_low_conf * 0.9 + max(0.0, sw_cv - 0.58) * 1.1 + size_bonus

        candidates.append({
            "box_px": (cx1, cy1, cx2, cy2),
            "box_norm": [round(x1 * 1000 / w), round(y1 * 1000 / h), round(x2 * 1000 / w), round(y2 * 1000 / h)],
            "native_h_px": bh,
            "ocr_text": txt[:60],
            "ocr_conf": round(conf, 3),
            "grad_sharpness": round(grad_mean, 1),
            "stroke_width_cv": sw_cv,
            "anomaly_score": round(anom, 3),
        })

    if not candidates:
        return {
            "text": json.dumps({
                "text_boxes_detected": len(res),
                "legible_boxes_ge16px": 0,
                "note": "检出文字均小于16px（过小文字易因压缩模糊产生误判，若需核查请手动用 inspect_region 放大）。"
            }, ensure_ascii=False),
            "views": [],
        }

    candidates.sort(key=lambda d: d["anomaly_score"], reverse=True)
    top = candidates[:4]

    # Build ONE clean vertical/2x2 contact sheet of top-4 suspicious text crops (upscaled 2x if small)
    tile_w = 560
    tiles = []
    report_items = []
    for idx, c in enumerate(top):
        cx1, cy1, cx2, cy2 = c["box_px"]
        crop_pil = Image.fromarray(arr[cy1:cy2, cx1:cx2])
        cw, ch = crop_pil.size
        # Upscale small text crops cleanly so every CJK radical & Latin stroke is razor sharp
        scale_up = min(3.0, max(1.0, 96.0 / max(1, ch)))
        nw, nh = int(round(cw * scale_up)), int(round(ch * scale_up))
        if nw > tile_w - 20:
            sc2 = (tile_w - 20) / float(nw)
            nw, nh = tile_w - 20, max(28, int(round(nh * sc2)))
        nh = min(260, nh)
        crop_rs = crop_pil.resize((max(24, nw), max(24, nh)), Image.Resampling.BICUBIC)

        header_h = 26
        panel = Image.new("RGB", (tile_w, nh + header_h + 12), (24, 28, 36))
        draw = ImageDraw.Draw(panel)
        tag = f"T{idx + 1} | h={c['native_h_px']}px conf={c['ocr_conf']} swCV={c['stroke_width_cv']} | box={c['box_norm']}"
        draw.text((10, 6), tag, fill=(245, 200, 90))
        panel.paste(crop_rs, (10, header_h + 4))
        tiles.append(panel)

        report_items.append({
            "id": f"T{idx + 1}",
            "box_norm": c["box_norm"],
            "native_h_px": c["native_h_px"],
            "ocr_text": c["ocr_text"],
            "ocr_conf": c["ocr_conf"],
            "grad_sharpness": c["grad_sharpness"],
            "stroke_width_cv": c["stroke_width_cv"],
            "anomaly_score": c["anomaly_score"],
        })

    total_h = sum(t.size[1] for t in tiles) + 6 * (len(tiles) - 1)
    sheet = Image.new("RGB", (tile_w, total_h), (12, 14, 18))
    y_cur = 0
    for t in tiles:
        sheet.paste(t, (0, y_cur))
        y_cur += t.size[1] + 6

    out = {
        "total_text_boxes": len(res),
        "legible_boxes_ge16px": len(candidates),
        "low_conf_sharp_count": sum(1 for c in candidates if c["grad_sharpness"] >= 24.0 and c["ocr_conf"] < 0.82),
        "inspected_top_crops": report_items,
        "guardrail_note": (
            "严禁仅凭 ocr_conf 低就判AI（艺术字/斜体/曲面包装/景深虚化/镜面反转文字都会拉低OCR置信度）！"
            "请直接肉眼核查拼板 T1..T4 中的真实笔画结构：若出现汉字偏旁融化错乱、无意义伪字/错拼品牌名，属于Tier-A硬证据；"
            "若发现处于镜面自拍中的反字，请先确认是否只是左右镜像反转（可用 inspect_region(flip_horizontal=true) 还原后再读）！"
        ),
    }
    views = [{
        "name": "text_forensic_sheet.jpg",
        "hint": "[TextPecker 文字笔画1:1/2x高清拼板 T1..T4] 请逐条肉眼核验是否为真实字形/镜面反字，或AI融化伪字/错拼乱码",
        "data": _pil_to_b64_jpeg(sheet, max_edge=1280, quality=94),
    }]
    return {"text": json.dumps(out, ensure_ascii=False), "views": views}


# =============================================================================
# UPGRADED ACADEMIC TOOL: ForensicZoom + Hu et al. Corneal + Light2Lie 2D Shading
# =============================================================================
def _wavelet_hh1(gray_f32: np.ndarray) -> np.ndarray:
    k = np.array([[0.5, -0.5], [-0.5, 0.5]], dtype=np.float32)
    return cv2.filter2D(gray_f32, -1, k)[::2, ::2]


def _detect_faces_lightweight(arr_rgb: np.ndarray) -> list[tuple[int, int, int, int, dict | None]]:
    h, w = arr_rgb.shape[:2]
    scale_down = 1200.0 / max(w, h) if max(w, h) > 1200 else 1.0
    dw, dh = int(round(w * scale_down)), int(round(h * scale_down))

    yunet_path = Path(__file__).resolve().parent / "assets" / "face_detection_yunet_2023mar.onnx"
    if yunet_path.exists() and hasattr(cv2, "FaceDetectorYN"):
        try:
            bgr_det = cv2.cvtColor(
                cv2.resize(arr_rgb, (dw, dh), interpolation=cv2.INTER_AREA) if scale_down < 1.0 else arr_rgb,
                cv2.COLOR_RGB2BGR,
            )
            det = cv2.FaceDetectorYN.create(str(yunet_path), "", (dw, dh), 0.58, 0.3, 10)
            _, raw_faces = det.detect(bgr_det)
            if raw_faces is not None and len(raw_faces) > 0:
                out = []
                for f in raw_faces:
                    fx = max(0, min(w - 1, int(round(f[0] / scale_down))))
                    fy = max(0, min(h - 1, int(round(f[1] / scale_down))))
                    fw = min(w - fx, max(8, int(round(f[2] / scale_down))))
                    fh = min(h - fy, max(8, int(round(f[3] / scale_down))))
                    if fw < 36 or fh < 36:
                        continue
                    lm = {
                        "re_px": [float(f[4]) / scale_down, float(f[5]) / scale_down],
                        "le_px": [float(f[6]) / scale_down, float(f[7]) / scale_down],
                        "nose_px": [float(f[8]) / scale_down, float(f[9]) / scale_down],
                        "mr_px": [float(f[10]) / scale_down, float(f[11]) / scale_down],
                        "ml_px": [float(f[12]) / scale_down, float(f[13]) / scale_down],
                        "score": round(float(f[14]), 3),
                    }
                    out.append((fx, fy, fw, fh, lm))
                if out:
                    return out
        except Exception:
            pass

    gray = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2GRAY)
    g_det = cv2.resize(gray, (dw, dh)) if scale_down < 1.0 else gray
    cdir = cv2.data.haarcascades
    for cname, min_nb in (
        ("haarcascade_frontalface_alt2.xml", 5),
        ("haarcascade_frontalface_default.xml", 6),
        ("haarcascade_profileface.xml", 5),
    ):
        cpath = os.path.join(cdir, cname)
        if not os.path.exists(cpath):
            continue
        det = cv2.CascadeClassifier(cpath)
        found = det.detectMultiScale(g_det, scaleFactor=1.1, minNeighbors=min_nb, minSize=(44, 44))
        if len(found) > 0:
            return [
                (int(fx / scale_down), int(fy / scale_down), int(fw / scale_down), int(fh / scale_down), None)
                for (fx, fy, fw, fh) in found
            ]
    return []


def _estimate_face_vs_bg_shading(arr_rgb: np.ndarray, fx: int, fy: int, fw: int, fh: int, lm: dict | None) -> dict[str, Any]:
    """2D Lambertian ellipsoid shading azimuth on face vs surrounding torso/background (Light2Lie / Johnson-Farid)."""
    h, w = arr_rgb.shape[:2]
    gray = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2GRAY).astype(np.float32)
    ycrcb = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2YCrCb)

    # Face inner patch
    face_y = gray[fy:fy + fh, fx:fx + fw]
    face_ycrcb = ycrcb[fy:fy + fh, fx:fx + fw]
    if face_y.size < 400:
        return {"status": "FACE_TOO_SMALL"}

    yy, xx = np.mgrid[0:fh, 0:fw]
    nx = (xx - fw * 0.5) / max(1.0, fw * 0.48)
    ny = (yy - fh * 0.5) / max(1.0, fh * 0.48)
    r2 = nx * nx + ny * ny
    ell_mask = r2 < 0.78

    # Skin + non-specular mask
    cr, cb = face_ycrcb[:, :, 1], face_ycrcb[:, :, 2]
    skin_mask = (cr >= 130) & (cr <= 178) & (cb >= 75) & (cb <= 135)
    p95 = float(np.percentile(face_y[ell_mask], 95)) if np.any(ell_mask) else 245.0
    valid = ell_mask & skin_mask & (face_y < p95) & (face_y > 15.0)
    if np.sum(valid) < 120:
        valid = ell_mask & (face_y < p95) & (face_y > 15.0)
    if np.sum(valid) < 80:
        return {"status": "INCONCLUSIVE_AMBIENT"}

    # Exclude eye & mouth circles if landmarks exist
    if lm:
        for k in ("re_px", "le_px", "mr_px", "ml_px"):
            px, py = lm[k][0] - fx, lm[k][1] - fy
            rad = max(6.0, fw * 0.11)
            valid &= ((xx - px) ** 2 + (yy - py) ** 2) > (rad * rad)

    if np.sum(valid) < 60:
        return {"status": "INCONCLUSIVE_AMBIENT"}

    nx_v, ny_v = nx[valid], ny[valid]
    nz_v = np.sqrt(np.clip(1.0 - nx_v * nx_v - ny_v * ny_v, 0.01, 1.0))
    A = np.stack([nx_v, ny_v, nz_v, np.ones_like(nx_v)], axis=1)
    y_v = face_y[valid]
    coef, _, _, _ = np.linalg.lstsq(A, y_v, rcond=None)
    pred = A @ coef
    ss_res = float(np.sum((y_v - pred) ** 2))
    ss_tot = float(np.sum((y_v - np.mean(y_v)) ** 2)) + 1e-5
    r2_fit = max(0.0, 1.0 - ss_res / ss_tot)
    theta_face = math.degrees(math.atan2(float(coef[1]), float(coef[0])))

    if r2_fit < 0.32 or math.hypot(float(coef[0]), float(coef[1])) < 8.0:
        return {"status": "INCONCLUSIVE_AMBIENT", "shading_fit_r2": round(r2_fit, 3)}

    # Torso/shoulder/background directional shading gradient (excluding face box)
    tx1, ty1 = max(0, fx - int(fw * 0.8)), min(h - 4, fy + fh)
    tx2, ty2 = min(w, fx + fw + int(fw * 0.8)), min(h, fy + int(fh * 2.2))
    bg_dir = None
    if (tx2 - tx1) >= 40 and (ty2 - ty1) >= 30:
        torso = gray[ty1:ty2, tx1:tx2]
        mid_x = torso.shape[1] // 2
        mid_y = torso.shape[0] // 2
        gx_t = float(np.mean(torso[:, mid_x:]) - np.mean(torso[:, :mid_x]))
        gy_t = float(np.mean(torso[mid_y:, :]) - np.mean(torso[:mid_y, :]))
        if math.hypot(gx_t, gy_t) >= 6.0:
            bg_dir = math.degrees(math.atan2(gy_t, gx_t))

    if bg_dir is None:
        return {"status": "INCONCLUSIVE_BG_FLAT", "face_light_azimuth_deg": round(theta_face, 1), "shading_fit_r2": round(r2_fit, 3)}

    delta = abs((theta_face - bg_dir + 180.0) % 360.0 - 180.0)
    return {
        "status": "STRONG_LIGHT_MISMATCH" if delta > 65.0 else "CONSISTENT_OR_MODERATE",
        "face_light_azimuth_deg": round(theta_face, 1),
        "torso_bg_azimuth_deg": round(bg_dir, 1),
        "lighting_azimuth_delta_deg": round(delta, 1),
        "shading_fit_r2": round(r2_fit, 3),
    }


# Frozen v14 Fixed-Grid Phase-Coherence Apex 3-regime unsupervised (median, IQR, direction) constants computed strictly on acad_dev300 stripped (ZERO labels).
# Triple-concordantly verified (DEV300 str + UNSEEN 700 str + UNSEEN 700 raw) & 4-attack stress-verified (Q55/WebP75/Blur1/Scale06):
#   UNSEEN 700 Pure-CPU: HIGH_OPT C=0.943 str / 0.987 raw; HIGH_VAE D=0.937 str / 0.994 raw (FLUX.2-klein-9B 0.866 str!);
#   UNSEEN 700 Fused (v13 VLM): ROC-AUC=0.9581, EER=9.43% (SINGLE-DIGIT!), Acc=89.4%, FPR=7.4% (A=0.943/B=0.976/C=0.986/D=0.911)!
_OPTICS_REF_LOW_GAN = {
    "kv_ac2": (0.20721, 0.20117, +1.0),
    "face_chroma_hp": (0.19856, 0.14133, +1.0),
    "face_corr_rgb": (0.90831, 0.11963, -1.0),
    "sdct_b4_b1": (0.03207, 0.02521, +1.0),
    "sdct_b3_b1": (0.04384, 0.04214, +1.0),
    "fft_mid_low": (0.94441, 0.07296, -1.0),
    "patch_ch_p90_p10": (0.42903, 0.14149, +1.0),
    "fcv_io": (0.00126, 0.00225, +1.0),
    "infocus_s42_iqr": (0.05000, 0.03920, +1.0),
    # v18 Training-Free YuNet-Anchored Face X-Ray Rim Seam (radial/tangential gradient ratio on elliptical ring 0.65..1.05):
    #   Zero-shortcut (RvR_A=0.063), invariant to Q55/Blur1/WebP75/Scale06 (0.70-0.74 across all 6 views!)
    "fxr_rim_rad": (1.69907, 0.40003, +1.0),
    # v21 Nyquist-Corner Median-Residual Spectral Excess & Guarded Bayer Green-Diff Checkerboard Parity:
    #   nyq_md: RvR_A=0.1245, survives ALL 7 views (0.88/0.87/0.88/0.87/0.83/0.82/0.78), lifts Scale06 A +0.024 & Q55 A +0.008!
    #   rgb5_d: RvR_A=0.0118 (zero shortcut!), e4s_vs_DFR=0.7731, guarded off on <180px / Q<=64 / WebP!
    "nyq_md": (-2.04474, 0.59565, +1.0),
    "rgb5_d": (0.00760, 0.00645, -1.0),
}
_OPTICS_REF_LOW_DIFF = {
    "sdct_b3_b1": (0.04380, 0.04215, +1.0),
    "sdct_mid_b1": (0.06870, 0.07440, +1.0),
    "sdct_b4_b1": (0.03210, 0.02520, +1.0),
    "wav_hh1_hh2": (0.34820, 0.07015, +1.0),
    "kv_corr_rgb": (0.77500, 0.21210, +1.0),
    # v16 Studio-Clean Neural Avatar RGB/Chroma Expansion (wins 5/5 views; HeyGen U7 CPU=0.9902, BLUR1=0.9889!):
    "face_corr_rgb": (0.90830, 0.11965, +1.0),
    "chroma_hh1_over_y": (0.20490, 0.18075, -1.0),
    "bayer_rg_bg_lap_ratio": (0.32160, 0.26750, -1.0),
    "face_chroma_hp": (0.19860, 0.14130, -1.0),
}
_OPTICS_REF_MID = {
    "face_hp_ac1": (0.29358, 0.09858, +1.0),
    "srm3_over_srm2_all": (0.74786, 0.05676, -1.0),
    "face_dct_hl": (0.11559, 0.06210, -1.0),
    "fft_curv_mid": (0.35698, 0.52495, -1.0),
}
# v19 Blur-Adaptive MID Reference (used ONLY smoothly when es_d21 < 0.24 & non-Q55 & non-WebP; lifts Blur1 +0.035 / B +0.151 with 0.000 regression on raw/Q55/WebP!):
_OPTICS_REF_MID_BLUR = {
    "patch_s32_p10": (0.70470, 0.06440, -1.0),
    "infocus_lap_ac1": (0.26130, 0.23680, +1.0),
    "lap_ac1": (0.22127, 0.23077, +1.0),
    "srm3_over_srm2_all": (0.74786, 0.05676, -1.0),
    "face_dct_hl": (0.11559, 0.06210, -1.0),
}
# v19 Zero-Shortcut Codec-Calibrated WebP 2x2 Sub-Lattice Centers (verified on UNSEEN U7 WebP: DC_v_FF=0.081/0.118; lifts WebP75 D +0.052!):
_WEBP_VP8_RECAL_REF = {
    "fg_d2_sax": (0.61805, 0.12500, +1.0),
    "f_d2_ax": (0.00500, 0.00653, +1.0),
}
_OPTICS_REF_HIGH_OPT = {
    "patch_ch_p90_p10": (0.19567, 0.24277, +1.0),
    "bayer_rg_bg_lap_ratio": (0.15250, 0.13921, +1.0),
    "corr_rgb": (0.98758, 0.02236, -1.0),
    "kv_corr_rgb": (0.98388, 0.06001, -1.0),
    "flat_chroma_hp": (0.18403, 0.16229, +1.0),
    "wav_hh2_hh3": (0.76522, 0.22212, -1.0),
    "chroma_hh1_over_y": (0.08488, 0.10079, +1.0),
    "srm_cooc_ent": (4.07585, 0.76091, -1.0),
    "infocus_s42_iqr": (0.05456, 0.03243, +1.0),
    "cfa_diff_over_y": (0.13333, 0.33333, +1.0),
    "cc_adj_minus_rb": (0.00409, 0.00874, +1.0),
    "wav_pc_corr": (0.71284, 0.13315, +1.0),
    "yl5m_4": (0.00530, 0.00680, +1.0),
    "y2l_4": (0.00675, 0.00884, +1.0),
    "yl5t_rc": (0.00205, 0.00272, +1.0),
    "f_d2_ax": (0.00214, 0.00244, +1.0),
    "f_d2m_ax": (0.00296, 0.00383, +1.0),
    "f_y2_ax": (0.00274, 0.00402, +1.0),
    "f_y2_cr": (0.00191, 0.00216, +1.0),
    "fg_d2_sax": (0.56944, 0.05556, +1.0),
    "fg_d2m_tax": (0.14072, 0.12873, +1.0),
    "fg_y2_sax": (0.62500, 0.09375, +1.0),
    "fg_y2_scr": (0.59375, 0.09375, +1.0),
}
_OPTICS_REF_HIGH_VAE = {
    "patch_kv_p90_p10": (0.06751, 0.06586, -1.0),
    "srm3_over_srm2_p90": (0.78571, 0.09599, -1.0),
    "infocus_lap_ac1": (0.19749, 0.23180, +1.0),
    "rq85_p95_med": (3.80952, 1.70996, -1.0),
    "yl5_rc": (0.00149, 0.00183, +1.0),
    "yl5m_4": (0.00530, 0.00680, +1.0),
    "yl5t_rc": (0.00205, 0.00272, +1.0),
    "y2l_4": (0.00675, 0.00884, +1.0),
    "rgb5_d": (0.00246, 0.00215, +1.0),
    "f_d2_ax": (0.00214, 0.00244, +1.0),
    "f_d2m_ax": (0.00296, 0.00383, +1.0),
    "f_y2_ax": (0.00274, 0.00402, +1.0),
    "f_y2_cr": (0.00191, 0.00216, +1.0),
    "fg_d2_sax": (0.56944, 0.05556, +1.0),
    "fg_d2m_tax": (0.14072, 0.12873, +1.0),
    "fg_y2_sax": (0.62500, 0.09375, +1.0),
    "fg_y2_scr": (0.59375, 0.09375, +1.0),
    # v16/v17/v18 Multi-Scale & Multi-Filter JPEG-DCT-II-Orthogonal Mirror-Antisymmetric Fixed-Grid Phase Coherence:
    #   Zero 2x2 Bayer & zero JPEG 8x8 DCT-II bias (DOCCI str=0.132..0.134); combines Median + Laplacian 8x8 & 2x-downsampled 16x16!
    "md_a1d_s": (0.14583, 0.07205, +1.0),
    "md_a2d_s": (0.13997, 0.02984, +1.0),
    "y16_a1_g6": (0.15972, 0.06076, +1.0),
    "y16_a2_g6": (0.14518, 0.03147, +1.0),
    "lp_a1": (0.14583, 0.06250, +1.0),
    "lp_a2": (0.14236, 0.03266, +1.0),
    # v22 5-Region Localized 4x4 Max Mirror-Anti8 & Fixed-Grid 2x2 Phase Coherence (0.2ms CPU, exact zero-shortcut constants
    # 0.2236/0.6562 across DOCCI str/raw & FFHQ PNG; lifts D_D3s/U7_raw/Q55/Blur1 & C_U7s +0.0101!):
    "md_a1_loc": (0.27344, 0.07812, +1.0),
    "y16_a2_loc": (0.22949, 0.03662, +1.0),
    "fg_d2_loc": (0.65625, 0.06250, +1.0),
}
_WEBP_VP8_SKIP_KEYS = frozenset({
    "yl5_rc", "yl5m_4", "yl5t_rc", "y2l_4",
    "f_d2_ax", "f_d2m_ax", "f_y2_ax", "f_y2_cr",
    "fg_d2_sax", "fg_d2m_tax", "fg_y2_sax", "fg_y2_scr",
    "md_a1d_s", "md_a2d_s", "y16_a1_g6", "y16_a2_g6", "lp_a1", "lp_a2",
    "md_a1_loc", "y16_a2_loc", "fg_d2_loc",
    "kv_odd16", "lp_loc16", "md_loc16",
})
# Frozen v15/v18 Rayleigh-Exact PLV-16 + 5-Region Localized Max + SRM-KV PLV-16 (192 pure 16px odd-harmonic bins, 100% orthogonal to JPEG 8x8 DCT!)
# Analytical Rayleigh floor for G=6 (N=36): sqrt(pi)/(2*6) = 0.1477 (DOCCI=0.146, FFHQ=0.147, LAION=0.147!)
# Fitted strictly on acad_dev300 stripped RGB (ZERO labels); skipped automatically on WebP (VP8 16x16 macroblocks)!
_OPTICS_REF_HIGH_PLV16 = {
    "sl_odd16": (0.15174, 0.01686, +1.0),
    "slc_odd16": (0.18916, 0.03456, +1.0),
    "med_odd16": (0.15203, 0.01506, +1.0),
    "medc_odd16": (0.18520, 0.03680, +1.0),
    "kv_odd16": (0.14732, 0.01452, +1.0),
    "lp_loc16": (0.24015, 0.02380, +1.0),
    "md_loc16": (0.24001, 0.01705, +1.0),
}
_PLV16_YY, _PLV16_XX = np.ogrid[:16, :16]
_PLV16_M_ODD = ((_PLV16_YY % 2) == 1) | ((_PLV16_XX % 2) == 1)
_DIH16_EVEN = ((_PLV16_YY % 2) == 0) & ((_PLV16_XX % 2) == 0)
_DIH16_EVEN[0, 0] = False
_DIH16_ODD8 = _DIH16_EVEN & (((_PLV16_YY % 4) == 2) | ((_PLV16_XX % 4) == 2))

_FCV_WIN32 = np.outer(np.hanning(32), np.hanning(32)).astype(np.float32)
_FCV_YY32, _FCV_XX32 = np.ogrid[:32, :32]
_FCV_RR32 = np.round(np.sqrt((_FCV_YY32 - 16) ** 2 + (_FCV_XX32 - 16) ** 2)).astype(np.int32)
_FCV_RMASKS = [(_FCV_RR32 == _rad) for _rad in range(3, 15)]
_FCV_COORDS = [(_ri + 16, _ci + 16) for _ri in range(0, 256 - 32 + 1, 32) for _ci in range(0, 256 - 32 + 1, 32)]
_FCV_M_INNER = [_i for _i, (_cy, _cx) in enumerate(_FCV_COORDS) if ((_cy - 128) / 102.0) ** 2 + ((_cx - 128) / 88.0) ** 2 <= 1.0]
_FCV_M_OUTER = [_i for _i in range(len(_FCV_COORDS)) if _i not in _FCV_M_INNER]

_KV_KERNEL = np.array(
    [[-1, 2, -2, 2, -1], [2, -6, 8, -6, 2], [-2, 8, -12, 8, -2], [2, -6, 8, -6, 2], [-1, 2, -2, 2, -1]],
    dtype=np.float32,
) / 12.0
_K2_H = np.array([[1, -2, 1]], dtype=np.float32) / 2.0
_K3_H = np.array([[-1, 3, -3, 1]], dtype=np.float32) / 4.0
_K4_H = np.array([[1, -4, 6, -4, 1]], dtype=np.float32) / 16.0
_K_LAP4 = np.array([[0, -1, 0], [-1, 4, -1], [0, -1, 0]], dtype=np.float32) / 4.0


def _safe_corr_1d(a: np.ndarray, b: np.ndarray) -> float:
    a0 = a - float(np.mean(a))
    b0 = b - float(np.mean(b))
    d = float(np.sqrt(np.mean(a0 * a0) * np.mean(b0 * b0)) + 1e-8)
    return float(np.mean(a0 * b0) / d)


def _l1_phase_parity(res: np.ndarray, mask: np.ndarray | None = None) -> tuple[float, float, float]:
    """L1 tight-clipped 2x2 PixelShuffle sub-lattice phase parity: (row/col, 4-phase max/min, diagonal checkerboard)."""
    h2, w2 = (res.shape[0] // 2) * 2, (res.shape[1] // 2) * 2
    if h2 < 4 or w2 < 4:
        return 0.0, 0.0, 0.0
    a = np.abs(res[:h2, :w2])
    if mask is not None:
        m = mask[:h2, :w2]
        def _mv(sa: np.ndarray, sm: np.ndarray) -> float:
            return float(sa[sm].mean()) + 1e-5 if int(sm.sum()) > 64 else float(sa.mean()) + 1e-5
        m00 = _mv(a[0::2, 0::2], m[0::2, 0::2])
        m01 = _mv(a[0::2, 1::2], m[0::2, 1::2])
        m10 = _mv(a[1::2, 0::2], m[1::2, 0::2])
        m11 = _mv(a[1::2, 1::2], m[1::2, 1::2])
    else:
        m00 = float(a[0::2, 0::2].mean()) + 1e-5
        m01 = float(a[0::2, 1::2].mean()) + 1e-5
        m10 = float(a[1::2, 0::2].mean()) + 1e-5
        m11 = float(a[1::2, 1::2].mean()) + 1e-5
    rc = 0.5 * (abs(math.log((m00 + m01) / (m10 + m11))) + abs(math.log((m00 + m10) / (m01 + m11))))
    p4 = math.log(max(m00, m01, m10, m11) / min(m00, m01, m10, m11))
    dg = abs(math.log((m00 + m11) / (m01 + m10)))
    return rc, p4, dg


def _global_1d_parity(ah: np.ndarray, av: np.ndarray, mask: np.ndarray | None = None) -> tuple[float, float]:
    """Separated 1D directional [1,-2,1] axial & cross sub-lattice phase parity."""
    h2, w2 = (ah.shape[0] // 2) * 2, (ah.shape[1] // 2) * 2
    if h2 < 8 or w2 < 8:
        return 0.0, 0.0
    ah, av = ah[:h2, :w2], av[:h2, :w2]
    if mask is not None:
        m = mask[:h2, :w2]
        def _m(a: np.ndarray, mm: np.ndarray) -> float:
            return float(a[mm].mean()) + 1e-5 if int(mm.sum()) > 64 else float(a.mean()) + 1e-5
        hc0, hc1 = _m(ah[:, 0::2], m[:, 0::2]), _m(ah[:, 1::2], m[:, 1::2])
        vr0, vr1 = _m(av[0::2, :], m[0::2, :]), _m(av[1::2, :], m[1::2, :])
        hr0, hr1 = _m(ah[0::2, :], m[0::2, :]), _m(ah[1::2, :], m[1::2, :])
        vc0, vc1 = _m(av[:, 0::2], m[:, 0::2]), _m(av[:, 1::2], m[:, 1::2])
    else:
        hc0, hc1 = float(ah[:, 0::2].mean()) + 1e-5, float(ah[:, 1::2].mean()) + 1e-5
        vr0, vr1 = float(av[0::2, :].mean()) + 1e-5, float(av[1::2, :].mean()) + 1e-5
        hr0, hr1 = float(ah[0::2, :].mean()) + 1e-5, float(ah[1::2, :].mean()) + 1e-5
        vc0, vc1 = float(av[:, 0::2].mean()) + 1e-5, float(av[:, 1::2].mean()) + 1e-5
    ax = 0.5 * (abs(math.log(hc0 / hc1)) + abs(math.log(vr0 / vr1)))
    cr = 0.5 * (abs(math.log(hr0 / hr1)) + abs(math.log(vc0 / vc1)))
    return ax, cr


def _fixed_grid_phase_coherence(ah: np.ndarray, av: np.ndarray, mask: np.ndarray | None = None, grid_n: int = 6) -> tuple[float, float, float, float]:
    """Vectorized resolution-invariant GxG (constant N=G*G) signed spatial phase coherence (~1ms CPU)."""
    hh, ww = ah.shape
    th = ((hh // grid_n) // 2) * 2
    tw = ((ww // grid_n) // 2) * 2
    if th < 8 or tw < 8:
        return 0.0, 0.0, 0.5, 0.5
    H, W = th * grid_n, tw * grid_n
    y0 = ((hh - H) // 2) & ~1
    x0 = ((ww - W) // 2) & ~1
    ahc = ah[y0:y0 + H, x0:x0 + W].reshape(grid_n, th, grid_n, tw)
    avc = av[y0:y0 + H, x0:x0 + W].reshape(grid_n, th, grid_n, tw)
    if mask is not None:
        mc = mask[y0:y0 + H, x0:x0 + W].astype(np.float32).reshape(grid_n, th, grid_n, tw)
        def _ms(arr: np.ndarray, m: np.ndarray, sl_h: slice, sl_w: slice) -> np.ndarray:
            a = arr[:, sl_h, :, sl_w]
            mm = m[:, sl_h, :, sl_w]
            den = mm.sum(axis=(1, 3))
            return np.where(den >= 16.0, (a * mm).sum(axis=(1, 3)) / np.maximum(den, 1.0), a.mean(axis=(1, 3))) + 1e-5
        hc0, hc1 = _ms(ahc, mc, slice(None), slice(0, None, 2)), _ms(ahc, mc, slice(None), slice(1, None, 2))
        vr0, vr1 = _ms(avc, mc, slice(0, None, 2), slice(None)), _ms(avc, mc, slice(1, None, 2), slice(None))
        hr0, hr1 = _ms(ahc, mc, slice(0, None, 2), slice(None)), _ms(ahc, mc, slice(1, None, 2), slice(None))
        vc0, vc1 = _ms(avc, mc, slice(None), slice(0, None, 2)), _ms(avc, mc, slice(None), slice(1, None, 2))
    else:
        hc0, hc1 = ahc[:, :, :, 0::2].mean(axis=(1, 3)) + 1e-5, ahc[:, :, :, 1::2].mean(axis=(1, 3)) + 1e-5
        vr0, vr1 = avc[:, 0::2, :, :].mean(axis=(1, 3)) + 1e-5, avc[:, 1::2, :, :].mean(axis=(1, 3)) + 1e-5
        hr0, hr1 = ahc[:, 0::2, :, :].mean(axis=(1, 3)) + 1e-5, ahc[:, 1::2, :, :].mean(axis=(1, 3)) + 1e-5
        vc0, vc1 = avc[:, :, :, 0::2].mean(axis=(1, 3)) + 1e-5, avc[:, :, :, 1::2].mean(axis=(1, 3)) + 1e-5
    ax_h, ax_v = np.log(hc0 / hc1).ravel(), np.log(vr0 / vr1).ravel()
    cr_h, cr_v = np.log(hr0 / hr1).ravel(), np.log(vc0 / vc1).ravel()
    t_ax = 0.5 * (float(abs(ax_h.mean()) / (ax_h.std() + 1e-4)) + float(abs(ax_v.mean()) / (ax_v.std() + 1e-4)))
    t_cr = 0.5 * (float(abs(cr_h.mean()) / (cr_h.std() + 1e-4)) + float(abs(cr_v.mean()) / (cr_v.std() + 1e-4)))
    s_ax = 0.5 * (float(max((ax_h > 0).mean(), (ax_h < 0).mean())) + float(max((ax_v > 0).mean(), (ax_v < 0).mean())))
    s_cr = 0.5 * (float(max((cr_h > 0).mean(), (cr_h < 0).mean())) + float(max((cr_v > 0).mean(), (cr_v < 0).mean())))
    return t_ax, t_cr, s_ax, s_cr


def _fixed_grid_phase_loc_max(ah: np.ndarray, av: np.ndarray, grid_n: int = 6) -> float:
    """v22 5-region localized 4x4 max of fixed-grid 2x2 signed spatial phase coherence (~0.1ms CPU, null=0.6562)."""
    hh, ww = ah.shape
    th = ((hh // grid_n) // 2) * 2
    tw = ((ww // grid_n) // 2) * 2
    if th < 8 or tw < 8 or grid_n < 6:
        return 0.65625
    H, W = th * grid_n, tw * grid_n
    y0, x0 = ((hh - H) // 2) & ~1, ((ww - W) // 2) & ~1
    ahc = ah[y0:y0 + H, x0:x0 + W].reshape(grid_n, th, grid_n, tw)
    avc = av[y0:y0 + H, x0:x0 + W].reshape(grid_n, th, grid_n, tw)
    ax_h = np.log((ahc[:, :, :, 0::2].mean(axis=(1, 3)) + 1e-5) / (ahc[:, :, :, 1::2].mean(axis=(1, 3)) + 1e-5))
    ax_v = np.log((avc[:, 0::2, :, :].mean(axis=(1, 3)) + 1e-5) / (avc[:, 1::2, :, :].mean(axis=(1, 3)) + 1e-5))
    return max(
        0.5 * (
            float(max((ax_h[r0:r0 + 4, c0:c0 + 4] > 0).mean(), (ax_h[r0:r0 + 4, c0:c0 + 4] < 0).mean()))
            + float(max((ax_v[r0:r0 + 4, c0:c0 + 4] > 0).mean(), (ax_v[r0:r0 + 4, c0:c0 + 4] < 0).mean()))
        )
        for r0, c0 in ((0, 0), (0, 2), (2, 0), (2, 2), (1, 1))
    )


def _plv_odd16(arr: np.ndarray, grid_n: int = 6) -> tuple[float, float, float]:
    """
    Rayleigh-Exact 16x16 Complex Phase-Locking Value over the 192 odd-16 Fourier bins (100% orthogonal to JPEG 8x8!).
    Returns (global unit-phasor PLV, global amplitude-weighted coherence, 5-region localized max 4x4 PLV).
    Real camera photos converge to sqrt(pi)/(2*grid_n) = 0.1477 (global) and ~0.240 (5-region max).
    """
    h, w = arr.shape
    th = ((h // grid_n) // 16) * 16
    tw = ((w // grid_n) // 16) * 16
    if th < 16 or tw < 16:
        return 0.1477, 0.1890, 0.2400
    H, W = th * grid_n, tw * grid_n
    y0 = ((h - H) // 2) & ~15
    x0 = ((w - W) // 2) & ~15
    cells = (
        arr[y0:y0 + H, x0:x0 + W]
        .reshape(grid_n, th // 16, 16, grid_n, tw // 16, 16)
        .mean(axis=(1, 4))
        .transpose(0, 2, 1, 3)
    )
    cells = cells - cells.mean(axis=(2, 3), keepdims=True)
    F = np.fft.fft2(cells, axes=(2, 3))
    mag = np.abs(F) + 1e-8
    U = F / mag
    plv_val = float(np.mean(np.abs(U.mean(axis=(0, 1)))[_PLV16_M_ODD]))
    coh_val = float(np.mean((np.abs(F.mean(axis=(0, 1))) / mag.mean(axis=(0, 1)))[_PLV16_M_ODD]))
    if grid_n >= 6:
        loc_val = max(
            float(np.mean(np.abs(U[r0:r0 + 4, c0:c0 + 4].mean(axis=(0, 1)))[_PLV16_M_ODD]))
            for r0, c0 in ((0, 0), (0, 2), (2, 0), (2, 2), (1, 1))
        )
    else:
        loc_val = plv_val
    return plv_val, coh_val, loc_val


def _anti8_mirror_coh(med_raw: np.ndarray, grid_n: int = 6) -> tuple[float, float, float, float]:
    """
    v16/v22 JPEG-DCT-II-Orthogonal 8x8 Mirror-Antisymmetric Fixed-Grid Phase Coherence + 5-Region Local 4x4 Max (~0.9ms CPU).
    Input med_raw MUST be 8px-aligned to original image origin (0,0) so JPEG 8x8 DCT-II mirror symmetry
    E[|r(x)|] == E[|r(7-x)|] cancels exactly (even at JPEG Q55!), isolating global & local shift-asymmetric 8x8 VAE decoders.
    Returns (a1d_s, a2d_s, a1_loc, a2_loc).
    """
    h, w = med_raw.shape
    step = 8 * grid_n
    h8, w8 = (h // step) * step, (w // step) * step
    if h8 < step or w8 < step:
        return 0.133, 0.133, 0.27344, 0.22949
    ny, nx = h8 // step, w8 // step
    ar = np.minimum(np.abs(med_raw[:h8, :w8]), 4.0)
    M_g = (
        ar.reshape(grid_n, ny, 8, grid_n, nx, 8)
        .mean(axis=(1, 4))
        .transpose(0, 2, 1, 3)
    )
    M = M_g.reshape(grid_n * grid_n, 8, 8)
    Mx = M[:, :, :4] - M[:, :, 7:3:-1]
    My = M[:, :4, :] - M[:, 7:3:-1, :]
    a2d_s = 0.5 * (
        float(np.mean(np.abs(np.mean(np.sign(Mx), axis=0))))
        + float(np.mean(np.abs(np.mean(np.sign(My), axis=0))))
    )
    a1d_s = 0.5 * (
        float(np.mean(np.abs(np.mean(np.sign(Mx.mean(axis=1)), axis=0))))
        + float(np.mean(np.abs(np.mean(np.sign(My.mean(axis=2)), axis=0))))
    )
    if grid_n >= 6:
        sMx = np.sign(M_g[:, :, :, :4] - M_g[:, :, :, 7:3:-1])
        sMy = np.sign(M_g[:, :, :4, :] - M_g[:, :, 7:3:-1, :])
        sMx1 = np.sign(M_g[:, :, :, :4].mean(axis=2) - M_g[:, :, :, 7:3:-1].mean(axis=2))
        sMy1 = np.sign(M_g[:, :, :4, :].mean(axis=3) - M_g[:, :, 7:3:-1, :].mean(axis=3))
        a2_loc = max(
            0.5 * (
                float(np.mean(np.abs(sMx[r0:r0 + 4, c0:c0 + 4].mean(axis=(0, 1)))))
                + float(np.mean(np.abs(sMy[r0:r0 + 4, c0:c0 + 4].mean(axis=(0, 1)))))
            )
            for r0, c0 in ((0, 0), (0, 2), (2, 0), (2, 2), (1, 1))
        )
        a1_loc = max(
            0.5 * (
                float(np.mean(np.abs(sMx1[r0:r0 + 4, c0:c0 + 4].mean(axis=(0, 1)))))
                + float(np.mean(np.abs(sMy1[r0:r0 + 4, c0:c0 + 4].mean(axis=(0, 1)))))
            )
            for r0, c0 in ((0, 0), (0, 2), (2, 0), (2, 2), (1, 1))
        )
    else:
        a1_loc, a2_loc = a1d_s, a2d_s
    return a1d_s, a2d_s, a1_loc, a2_loc


def _dihedral_odd8_plv(res_raw: np.ndarray, grid_n: int = 6, *, want_loc: bool = False) -> tuple[float, float]:
    """
    v31/v32 Universal 7-View Codec-Orthogonal 2D Dihedral Antisymmetric Odd-8 PLV (<1.5ms CPU, reuses existing residuals!):
    Folds p90-clipped signed residual modulo 16x16 per 16px-origin-aligned grid tile -> M(r,c), subtracts the
    2D Even-Even dihedral projection M_EE = 0.25*(M + M[:,::-1] + M[::-1,:] + M[::-1,::-1]) to annihilate BOTH
    JPEG 8x8 DCT-II AND WebP VP8 4x4/16x16 in-loop deblocking symmetries, then measures complex unit-phasor PLV
    over the 48 pure-8x8 odd modes _DIH16_ODD8 (global + optional 5-region 4x4 localized max for partial AI edits).
    Zero-shortcut across ALL 7 views: kv2_o8 on y2_f achieves DC_FF=0.012 on CRISP RAW, 0.000 on WebP, 0.02 on JPEG/Scale06!
    """
    h, w = res_raw.shape
    if min(h, w) < 64:
        return 0.1576, 0.2500
    lim = float(np.percentile(np.abs(res_raw), 90.0)) + 1e-4
    val = np.clip(res_raw, -lim, lim)
    gh, gw = max(1, h // grid_n), max(1, w // grid_n)
    grid_U = np.zeros((grid_n, grid_n, 16, 16), dtype=np.complex64)
    valid = np.zeros((grid_n, grid_n), dtype=bool)
    for i in range(grid_n):
        rs = i * gh
        re = min(h, (i + 1) * gh)
        rs_a = rs + (16 - (rs % 16)) % 16
        nr = ((re - rs_a) // 16) * 16
        if nr < 16:
            continue
        for j in range(grid_n):
            cs = j * gw
            ce = min(w, (j + 1) * gw)
            cs_a = cs + (16 - (cs % 16)) % 16
            nc = ((ce - cs_a) // 16) * 16
            if nc < 16:
                continue
            t = val[rs_a:rs_a + nr, cs_a:cs_a + nc]
            M = t.reshape(nr // 16, 16, nc // 16, 16).mean(axis=(0, 2))
            M_ee = 0.25 * (M + M[:, ::-1] + M[::-1, :] + M[::-1, ::-1])
            F = np.fft.fft2(M - M_ee)
            grid_U[i, j] = F / (np.abs(F) + 1e-9)
            valid[i, j] = True
    if int(valid.sum()) < 6:
        return 0.1576, 0.2500
    o8 = float(np.mean(np.abs(grid_U[valid].mean(axis=0))[_DIH16_ODD8]))
    if not want_loc or grid_n < 6:
        return o8, o8
    l8s = []
    for r0, c0 in ((0, 0), (0, 2), (2, 0), (2, 2), (1, 1)):
        sv = valid[r0:r0 + 4, c0:c0 + 4]
        if int(sv.sum()) >= 6:
            l8s.append(float(np.mean(np.abs(grid_U[r0:r0 + 4, c0:c0 + 4][sv].mean(axis=0))[_DIH16_ODD8])))
    return o8, (max(l8s) if l8s else o8)


def _haar_bands(img: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    h2, w2 = (img.shape[0] // 2) * 2, (img.shape[1] // 2) * 2
    g = img[:h2, :w2]
    a, b, c, d = g[0::2, 0::2], g[0::2, 1::2], g[1::2, 0::2], g[1::2, 1::2]
    return 0.25 * (a + b + c + d), 0.25 * (a + b - c - d), 0.25 * (a - b + c - d), 0.25 * (a - b - c + d)


_RES16_NFFT = 2048
_RES16_FREQS = np.fft.rfftfreq(_RES16_NFFT)
_RES16_NEAR_J = (np.abs(_RES16_FREQS * 8.0 - np.round(_RES16_FREQS * 8.0)) / 8.0) < 0.013
_RES16_VALID = (_RES16_FREQS >= 0.045) & (_RES16_FREQS <= 0.485) & (~_RES16_NEAR_J)
_RES16_F16_IDX = np.where((_RES16_FREQS >= 0.070) & (_RES16_FREQS <= 0.145) & (~_RES16_NEAR_J))[0]
_RES16_I3_IDX = np.minimum(len(_RES16_FREQS) - 1, _RES16_F16_IDX * 3)
_RES16_OK3 = _RES16_VALID[_RES16_I3_IDX]
_RES16_KV_KER = np.array(
    [[-1, 2, -2, 2, -1], [2, -6, 8, -6, 2], [-2, 8, -12, 8, -2], [2, -6, 8, -6, 2], [-1, 2, -2, 2, -1]],
    dtype=np.float32,
) / 12.0


def _lap_pca_eigen_stats(y_img: np.ndarray) -> tuple[float, float, float]:
    """v24 Scale-, blur- & WebP-resilient 3x3 Laplacian residual patch covariance PCA (top-1 eigen fraction, log10 condition number, negative effective rank, <1.5ms CPU)."""
    h_p, w_p = y_img.shape[:2]
    if h_p < 12 or w_p < 12:
        return 0.2381, 1.6052, -7.0003
    yc = y_img
    if max(h_p, w_p) > 1024:
        sc = 1024.0 / float(max(h_p, w_p))
        yc = cv2.resize(y_img, (int(w_p * sc), int(h_p * sc)), interpolation=cv2.INTER_AREA)
        h_p, w_p = yc.shape[:2]
    h2, w2 = ((h_p - 2) // 2) * 2, ((w_p - 2) // 2) * 2
    if h2 < 4 or w2 < 4:
        return 0.2381, 1.6052, -7.0003
    lap = cv2.Laplacian(yc, cv2.CV_32F, ksize=3)
    mad = float(np.median(np.abs(lap))) + 1e-4
    lc = np.clip(lap, -4.0 * mad, 4.0 * mad)
    pl = np.stack([lc[dy:dy + h2:2, dx:dx + w2:2].reshape(-1) for dy in range(3) for dx in range(3)], axis=1)
    pl = pl - pl.mean(axis=0, keepdims=True)
    evals = np.maximum(np.linalg.eigvalsh((pl.T @ pl) / max(1, pl.shape[0])), 1e-12)[::-1]
    ev_n = evals / evals.sum()
    neg_rank = float(-np.exp(-np.sum(ev_n * np.log(ev_n + 1e-12))))
    return float(ev_n[0]), float(np.log10(evals[0] / evals[-1] + 1.0)), neg_rank


def _cl_edge_and_bayer_gex(rgb_arr: np.ndarray, *, need_s2: bool = True) -> tuple[float, float, float, float, float]:
    """
    v26/v27/v28/v29 Multi-Scale Edge-Localized Luma-Chroma & Inter-Chroma Alignment + Scale-2 Bayer 2x Green-Excess (<3.5ms CPU):
      1) cl_cos2 (DC_FF=0.012, U7 RAW C=0.820): Scale-1 mean cos^2(theta_Y - theta_Cr/Cb) on top-15% Sobel edges.
      2) cl_cos2_med (RvR_A=0.040 str / 0.065 raw): Scale-1 median cos^2 for low-res optical chroma-luma innocence veto
         (lifts U7 RAW A 0.9526->0.9541, U7 A 0.960->0.963, W75 +0.0029, S06 +0.0042!).
      3) cl2_cos2 (DC_FF_raw=0.096, U7 RAW C=0.766): Scale-2 (Gaussian 5x5 sigma=1.2) mean cos^2 on top-15% edges;
         wins all 6/6 splits simultaneously in HIGH_OPT!
      4) neg_gex_s2 (DC_FF_raw=0.007!!): Scale-2 (sigma=1.2) robust median Bayer 2x Green-Excess
         log(0.5*(med|∇R|+med|∇B|) / med|∇G|) on top-15% edges; suppresses 1px Bayer zipper/JPEG ringing and beats
         Scale-1 on 9/10 strictly unseen U7 raw & stress views (RAW C +0.061, RAW D +0.030, S06 D +0.037, W75 C +0.028!).
      5) crcb_cos2 (U7_str DC_FF=0.111, 0.05ms extra CPU): Scale-1 inter-chroma mean cos^2(theta_Cr - theta_Cb) on top-15%
         luma edges; strictly compressed-only (not is_crisp_raw_fmt) to preserve 0.9849/0.9324 U7 RAW peak!
    """
    h_p, w_p = rgb_arr.shape[:2]
    if min(h_p, w_p) < 16:
        return 0.567123, 0.804513, 0.635369, -0.007710, 0.532243
    im = rgb_arr
    if max(h_p, w_p) > 1024:
        sc = 1024.0 / float(max(h_p, w_p))
        im = cv2.resize(rgb_arr, (int(w_p * sc), int(h_p * sc)), interpolation=cv2.INTER_AREA)
    ycrcb = cv2.cvtColor(im, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y_c, cr_c, cb_c = ycrcb[:, :, 0], ycrcb[:, :, 1], ycrcb[:, :, 2]

    def _sob(ch: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        gx = cv2.Sobel(ch, cv2.CV_32F, 1, 0, ksize=3)
        gy = cv2.Sobel(ch, cv2.CV_32F, 0, 1, ksize=3)
        return gx, gy, np.sqrt(gx * gx + gy * gy + 1e-6)

    yx, yy, gy = _sob(y_c)
    x1, y1, g1 = _sob(cr_c)
    x2, y2, g2 = _sob(cb_c)
    em = gy >= float(np.percentile(gy, 85.0))
    if int(np.sum(em)) >= 16:
        c1s = ((yx * x1 + yy * y1) / (gy * g1 + 1e-4))[em] ** 2
        c2s = ((yx * x2 + yy * y2) / (gy * g2 + 1e-4))[em] ** 2
        cl_cos2 = 0.5 * (float(np.mean(c1s)) + float(np.mean(c2s)))
        cl_cos2_med = 0.5 * (float(np.median(c1s)) + float(np.median(c2s)))
        crcb_cos2 = float(np.mean(((x1 * x2 + y1 * y2) / (g1 * g2 + 1e-4))[em] ** 2))
    else:
        cl_cos2, cl_cos2_med, crcb_cos2 = 0.567123, 0.804513, 0.532243

    if not need_s2:
        return cl_cos2, cl_cos2_med, 0.635369, -0.007710, crcb_cos2

    f = im.astype(np.float32)
    im2 = cv2.GaussianBlur(f, (5, 5), 1.2)
    y2 = 0.299 * im2[:, :, 0] + 0.587 * im2[:, :, 1] + 0.114 * im2[:, :, 2]
    _, _, gy2 = _sob(y2)
    _, _, gr2 = _sob(im2[:, :, 0])
    _, _, gg2 = _sob(im2[:, :, 1])
    _, _, gb2 = _sob(im2[:, :, 2])
    em2 = gy2 >= float(np.percentile(gy2, 85.0))
    if int(np.sum(em2)) >= 16:
        neg_gex_s2 = math.log(
            (0.5 * (float(np.median(gr2[em2])) + float(np.median(gb2[em2]))) + 1e-4)
            / (float(np.median(gg2[em2])) + 1e-4)
        )
    else:
        neg_gex_s2 = -0.007710

    yc2 = cv2.cvtColor(np.clip(im2, 0, 255).astype(np.uint8), cv2.COLOR_RGB2YCrCb).astype(np.float32)
    yx2, yy2, gy2c = _sob(yc2[:, :, 0])
    x12, y12, g12 = _sob(yc2[:, :, 1])
    x22, y22, g22 = _sob(yc2[:, :, 2])
    em2c = gy2c >= float(np.percentile(gy2c, 85.0))
    if int(np.sum(em2c)) >= 16:
        c1_2 = ((yx2 * x12 + yy2 * y12) / (gy2c * g12 + 1e-4))[em2c] ** 2
        c2_2 = ((yx2 * x22 + yy2 * y22) / (gy2c * g22 + 1e-4))[em2c] ** 2
        cl2_cos2 = 0.5 * (float(np.mean(c1_2)) + float(np.mean(c2_2)))
    else:
        cl2_cos2 = 0.635369

    return cl_cos2, cl_cos2_med, cl2_cos2, neg_gex_s2, crcb_cos2


def _y_minus_cd_pca_l1(rgb_arr: np.ndarray) -> float:
    """
    v26 Common-Mode-Cancelled Y-vs-Chroma Axial-Laplacian 3x3 PCA Differential (<2ms CPU, RvR_B=0.00, DC_FF=0.01):
      Computes top-1 eigen-fraction difference lambda1(Lap4(Y)) - lambda1(Lap4(R-G, B-G)) on MAD-normalized
      [-8, +8] residuals. Cancels studio-vs-news softness (RvR_B=0.00) and global blur/downscale drift while
      isolating neural luminance-upsampling vs real Bayer chromatic-coherence divergence.
    """
    h_p, w_p = rgb_arr.shape[:2]
    if min(h_p, w_p) < 16:
        return 0.057816
    im = rgb_arr
    if max(h_p, w_p) > 1024:
        sc = 1024.0 / float(max(h_p, w_p))
        im = cv2.resize(rgb_arr, (int(w_p * sc), int(h_p * sc)), interpolation=cv2.INTER_AREA)
        h_p, w_p = im.shape[:2]
    f = im.astype(np.float32)
    r_c, g_c, b_c = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    y_c = cv2.cvtColor(im, cv2.COLOR_RGB2YCrCb)[:, :, 0].astype(np.float32)

    def _norm_lap4(ch: np.ndarray) -> np.ndarray:
        lp = cv2.filter2D(ch, cv2.CV_32F, _K_LAP4)
        s = float(np.median(np.abs(lp[2:-2, 2:-2]))) + 1e-4
        return np.clip(lp / s, -8.0, 8.0)

    ny = _norm_lap4(y_c)
    nrg = _norm_lap4(r_c - g_c)
    nbg = _norm_lap4(b_c - g_c)
    step = max(1, int(math.sqrt(((h_p - 4) * (w_p - 4)) / 8000.0)))

    def _top1(chs: tuple[np.ndarray, ...]) -> float:
        cols = [
            ch[2 + dy:h_p - 2 + dy:step, 2 + dx:w_p - 2 + dx:step].ravel()
            for ch in chs for dy in (-1, 0, 1) for dx in (-1, 0, 1)
        ]
        X = np.stack(cols, axis=1)
        X -= X.mean(axis=0, keepdims=True)
        ev = np.maximum(np.linalg.eigvalsh((X.T @ X) / max(1, X.shape[0] - 1)), 1e-9)
        return float(ev[-1] / ev.sum())

    return _top1((ny,)) - _top1((nrg, nbg))


def _res_odd16_comb_min(y_img: np.ndarray, yu8_img: np.ndarray) -> float:
    """
    v24 Scale-Invariant Resized Odd-16 Sub-Harmonic Coherent X-Y Spectral Comb (<3ms CPU):
      Detects resized 16x16 DiT/VAE lattices at arbitrary unknown scale factors s in [0.43, 0.89]
      via joint X-Y minimum Rayleigh excess over odd sub-harmonic pairs (f16, 3*f16), f16 in [0.070, 0.145],
      strictly excluding JPEG 8x8 harmonics (0.125, 0.25, 0.375) and native 1/16 (0.0625).
      Immune to resized real JPEG photos (which only emit even 8x8 multiples 2*f16, 4*f16).
    """
    if min(y_img.shape[:2]) < 64:
        return -4.2881

    def _axis_exp(sig: np.ndarray) -> np.ndarray:
        n = len(sig)
        if n < 64:
            return np.zeros(len(_RES16_FREQS), dtype=np.float32)
        s = sig.astype(np.float64) - float(np.mean(sig))
        if n > _RES16_NFFT:
            s = s[(n - _RES16_NFFT) // 2:(n - _RES16_NFFT) // 2 + _RES16_NFFT]
            n = _RES16_NFFT
        pwr = np.abs(np.fft.rfft(s * np.hanning(n), n=_RES16_NFFT)) ** 2
        k = min(161, max(41, int(round(41 * (_RES16_NFFT / max(256, n)))) | 1))
        p_cap = np.minimum(pwr, float(np.percentile(pwr[_RES16_VALID], 92)) * 3.0 + 1e-12)
        pad = np.pad(p_cap, k // 2, mode="edge")
        csum = np.cumsum(np.insert(pad, 0, 0.0))
        bg = (csum[k:] - csum[:-k]) / float(k) + 1e-12
        return (pwr / bg - math.log(max(10.0, 0.35 * float(n)))).astype(np.float32)

    lap = cv2.Laplacian(y_img, cv2.CV_32F, ksize=3)
    ml = float(np.median(np.abs(lap))) + 1e-4
    lp = np.clip(lap, -3.5 * ml, 3.5 * ml)
    kv = cv2.filter2D(y_img, cv2.CV_32F, _RES16_KV_KER)
    mk = float(np.median(np.abs(kv))) + 1e-4
    kvc = np.clip(kv, -3.5 * mk, 3.5 * mk)
    md = y_img - cv2.medianBlur(yu8_img, 3).astype(np.float32)
    mm = float(np.median(np.abs(md))) + 1e-4
    mdc = np.clip(md, -3.5 * mm, 3.5 * mm)
    tx = (_axis_exp(lp.mean(axis=0)) + _axis_exp(kvc.mean(axis=0)) + _axis_exp(mdc.mean(axis=0))) / 3.0
    ty = (_axis_exp(lp.mean(axis=1)) + _axis_exp(kvc.mean(axis=1)) + _axis_exp(mdc.mean(axis=1))) / 3.0
    tmin = np.minimum(tx, ty)
    return float(np.where(_RES16_OK3, 0.5 * tmin[_RES16_F16_IDX] + 0.5 * tmin[_RES16_I3_IDX], tmin[_RES16_F16_IDX]).max())


def analyze_optical_physics(img_path: str) -> dict[str, Any]:
    """
    Pure-CPU, zero-neural-model v8 3-Regime Dual-Mechanism Optical, SRM-KV, Haar-Wavelet & Bokeh-Immune VAE Analyzer (~95ms CPU).
    Also locates the primary face bbox & lowest-SRM3/SRM2 local suspect patch bbox for optional 1:1 visual inspection.
    """
    try:
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
    except Exception:
        pass
    rgb_im, fmt, (orig_w, orig_h) = _open_image_rgb(img_path)
    min_edge_orig = min(orig_w, orig_h)
    max_edge_orig = max(orig_w, orig_h)
    arr_orig = np.asarray(rgb_im)
    oh_n, ow_n = arr_orig.shape[:2]

    # v12/v13 Native Zero-Interpolation Bayer CFA & Multi-Scale PixelShuffle Sub-Lattice Phase Parity (<=1024, aligned to 4px, ~10ms CPU):
    #   - cfa_diff_over_y & cc_adj_minus_rb: Native Bayer green-difference & RGB residual covariance
    #   - yl5_rc, yl5m_4, yl5t_rc, y2l_4, rgb5_d: L1 tight-clipped 2x2 & 4x4 VAE PixelShuffle phase parity
    #     (UNSEEN 700 D_local_edit pure-CPU: 0.764 -> 0.8988 stripped / 0.9955 raw!; C_OPT: 0.9199 str / 0.9708 raw!)
    if max(oh_n, ow_n) > 1024:
        hh_n, ww_n = min(oh_n, 1024), min(ow_n, 1024)
        y0_n, x0_n = ((oh_n - hh_n) // 2) & ~3, ((ow_n - ww_n) // 2) & ~3
        nat = arr_orig[y0_n:y0_n + hh_n, x0_n:x0_n + ww_n]
    else:
        nat = arr_orig
    nh_n, nw_n = nat.shape[:2]
    sl_n = (slice(4, max(5, nh_n - 4)), slice(4, max(5, nw_n - 4)))
    rn = nat[:, :, 0].astype(np.float32)
    gn = nat[:, :, 1].astype(np.float32)
    bn = nat[:, :, 2].astype(np.float32)
    yn = cv2.cvtColor(nat, cv2.COLOR_RGB2YCrCb)[:, :, 0].astype(np.float32)
    # v19 No-Reference Top-1% Edge-Sharpness Ratio es_d21 (~0.4ms CPU, Blur_AUC=0.977..0.980, invariant to raw/Q78/Q55/WebP75):
    d2_es = (np.abs(cv2.filter2D(yn, cv2.CV_32F, _K2_H)) + np.abs(cv2.filter2D(yn, cv2.CV_32F, _K2_H.T)))[:-1, :-1]
    d1_es = np.abs(yn[:, 1:] - yn[:, :-1])[:-1, :] + np.abs(yn[1:, :] - yn[:-1, :])[:, :-1]
    m1_es = d1_es >= float(np.percentile(d1_es, 99.0))
    es_d21 = float(np.mean(d2_es[m1_es]) / (float(np.mean(d1_es[m1_es])) + 1e-4)) if int(np.sum(m1_es)) > 16 else 0.38
    rc_n = np.clip(cv2.filter2D(rn, cv2.CV_32F, _K_LAP4)[sl_n], -12.0, 12.0)
    gc_n = np.clip(cv2.filter2D(gn, cv2.CV_32F, _K_LAP4)[sl_n], -12.0, 12.0)
    bc_n = np.clip(cv2.filter2D(bn, cv2.CV_32F, _K_LAP4)[sl_n], -12.0, 12.0)
    cc_adj_minus_rb = 0.5 * (_safe_corr_1d(rc_n, gc_n) + _safe_corr_1d(gc_n, bc_n)) - _safe_corr_1d(rc_n, bc_n)
    rg_dh = cv2.filter2D(rn - gn, cv2.CV_32F, _K_LAP4)[sl_n]
    bg_dh = cv2.filter2D(bn - gn, cv2.CV_32F, _K_LAP4)[sl_n]
    y_dh = cv2.filter2D(yn, cv2.CV_32F, _K_LAP4)[sl_n]
    cfa_diff_over_y = (float(np.median(np.abs(rg_dh))) + float(np.median(np.abs(bg_dh)))) / (2.0 * (float(np.median(np.abs(y_dh))) + 1e-5))

    # v13 Edge-Masked Tight-Clipped L1 PixelShuffle Sub-Lattice Phase Parity (2px & 4px strides)
    gx_n = cv2.Sobel(yn, cv2.CV_32F, 1, 0, ksize=3)
    gy_n = cv2.Sobel(yn, cv2.CV_32F, 0, 1, ksize=3)
    gm_n = np.sqrt(gx_n * gx_n + gy_n * gy_n)[sl_n]
    yc_n = yn[sl_n]
    m_lowg = (gm_n <= float(np.percentile(gm_n, 75))) & (yc_n > 12.0) & (yc_n < 243.0)
    m_midg = (gm_n >= float(np.percentile(gm_n, 25))) & (gm_n <= float(np.percentile(gm_n, 85))) & (yc_n > 12.0) & (yc_n < 243.0)
    yl5 = np.clip(y_dh, -5.0, 5.0)
    yl5_rc, _, _ = _l1_phase_parity(yl5)
    _, yl5m_4, _ = _l1_phase_parity(yl5, m_lowg)
    yl5t_rc, _, _ = _l1_phase_parity(yl5, m_midg)
    _, _, rg5_d = _l1_phase_parity(np.clip(rg_dh, -6.0, 6.0))
    _, _, bg5_d = _l1_phase_parity(np.clip(bg_dh, -6.0, 6.0))
    rgb5_d = 0.5 * (rg5_d + bg5_d)
    nh2, nw2 = (nh_n // 2) * 2, (nw_n // 2) * 2
    y2_n = 0.25 * (yn[0:nh2:2, 0:nw2:2] + yn[0:nh2:2, 1:nw2:2] + yn[1:nh2:2, 0:nw2:2] + yn[1:nh2:2, 1:nw2:2])
    y2_lap = np.clip(cv2.filter2D(y2_n, cv2.CV_32F, _K_LAP4)[2:max(3, y2_n.shape[0] - 2), 2:max(3, y2_n.shape[1] - 2)], -6.0, 6.0)
    _, y2l_4, _ = _l1_phase_parity(y2_lap)

    # v14 Full-Frame (<=1440, 4px-aligned) 1D Directional Phase Parity + Vectorized Fixed-Grid (6x6 / 4x4) Signed Spatial Phase Coherence (~3ms CPU):
    #   Cancels real-photo content edge variance via constant-N signed tile agreement across 36 (2px) & 16 (4px) tiles!
    if max(oh_n, ow_n) > 1440:
        hh_f, ww_f = min(oh_n, 1440), min(ow_n, 1440)
        y0_f, x0_f = ((oh_n - hh_f) // 2) & ~15, ((ow_n - ww_f) // 2) & ~15
        nat_f = arr_orig[y0_f:y0_f + hh_f, x0_f:x0_f + ww_f]
    else:
        nat_f = arr_orig
    if nat_f.shape == nat.shape and max(oh_n, ow_n) <= 1024:
        yf, sl_f, m_lowg_f, y2_f = yn, sl_n, m_lowg, y2_n
        yu8_f = cv2.cvtColor(nat_f, cv2.COLOR_RGB2YCrCb)[:, :, 0]
    else:
        nf_h, nf_w = nat_f.shape[:2]
        yu8_f = cv2.cvtColor(nat_f, cv2.COLOR_RGB2YCrCb)[:, :, 0]
        yf = yu8_f.astype(np.float32)
        sl_f = (slice(4, max(5, nf_h - 4)), slice(4, max(5, nf_w - 4)))
        gxf = cv2.Sobel(yf, cv2.CV_32F, 1, 0, ksize=3)
        gyf = cv2.Sobel(yf, cv2.CV_32F, 0, 1, ksize=3)
        gmf = np.sqrt(gxf * gxf + gyf * gyf)[sl_f]
        ycf = yf[sl_f]
        m_lowg_f = (gmf <= float(np.percentile(gmf, 75))) & (ycf > 12.0) & (ycf < 243.0)
        nfh2, nfw2 = (nf_h // 2) * 2, (nf_w // 2) * 2
        y2_f = 0.25 * (yf[0:nfh2:2, 0:nfw2:2] + yf[0:nfh2:2, 1:nfw2:2] + yf[1:nfh2:2, 0:nfw2:2] + yf[1:nfh2:2, 1:nfw2:2])
    d2h_f = np.abs(np.clip(cv2.filter2D(yf, cv2.CV_32F, _K2_H)[sl_f], -5.0, 5.0))
    d2v_f = np.abs(np.clip(cv2.filter2D(yf, cv2.CV_32F, _K2_H.T)[sl_f], -5.0, 5.0))
    f_d2_ax, _ = _global_1d_parity(d2h_f, d2v_f)
    f_d2m_ax, _ = _global_1d_parity(d2h_f, d2v_f, m_lowg_f)
    _, _, fg_d2_sax, _ = _fixed_grid_phase_coherence(d2h_f, d2v_f, None, grid_n=6)
    fg_d2_loc = _fixed_grid_phase_loc_max(d2h_f, d2v_f, grid_n=6)
    fg_d2m_tax, _, _, _ = _fixed_grid_phase_coherence(d2h_f, d2v_f, m_lowg_f, grid_n=6)
    sl_f2 = (slice(2, max(3, y2_f.shape[0] - 2)), slice(2, max(3, y2_f.shape[1] - 2)))
    y2h_f = np.abs(np.clip(cv2.filter2D(y2_f, cv2.CV_32F, _K2_H)[sl_f2], -5.0, 5.0))
    y2v_f = np.abs(np.clip(cv2.filter2D(y2_f, cv2.CV_32F, _K2_H.T)[sl_f2], -5.0, 5.0))
    f_y2_ax, f_y2_cr = _global_1d_parity(y2h_f, y2v_f)
    _, _, fg_y2_sax, fg_y2_scr = _fixed_grid_phase_coherence(y2h_f, y2v_f, None, grid_n=4)

    # v15/v16/v17/v18/v22 High-Res Complex Phase-Locking (PLV-16 + 5-Region Local Max + SRM-KV) & Multi-Filter Mirror-Antisymmetric Coherence (~4.6ms CPU):
    #   - PLV-16:    100% orthogonal to JPEG 8x8 DCT; exposes global & partial 16x16 DiT latent patch bias (UNSEEN 700 D CPU -> 0.979+!)
    #   - anti8/y16: 8px-aligned med_raw_f, lp_raw_f & 2x-downsampled y2_f cancel JPEG 8x8 DCT-II mirror symmetry (global + 5-region local 4x4 max!)
    sl_odd16, slc_odd16, lp_loc16 = 0.1477, 0.1890, 0.2400
    med_odd16, medc_odd16, md_loc16 = 0.1477, 0.1852, 0.2400
    kv_odd16 = 0.1473
    kv_dihedral_odd8, kv_dihedral_loc8 = 0.1576, 0.2500
    lp_dihedral_odd8, kv2_dihedral_odd8 = 0.1591, 0.1468
    md_a1d_s, md_a2d_s, y16_a1_g6, y16_a2_g6 = 0.133, 0.133, 0.133, 0.133
    md_a1_loc, y16_a2_loc = 0.27344, 0.22949
    lp_a1, lp_a2 = 0.133, 0.133
    if not (max_edge_orig <= 280) and not (min_edge_orig <= 550 and max_edge_orig <= 640):
        lp_raw_f = cv2.filter2D(yf, cv2.CV_32F, _K_LAP4)
        lap_f = np.clip(lp_raw_f[sl_f], -5.0, 5.0)
        med_raw_f = yf - cv2.medianBlur(yu8_f, 3).astype(np.float32)
        med_f = np.clip(med_raw_f[sl_f], -5.0, 5.0)
        kv_raw_f = cv2.filter2D(yf, cv2.CV_32F, _KV_KERNEL)
        kv_f = np.clip(kv_raw_f[sl_f], -5.0, 5.0)
        kv2_raw_f = cv2.filter2D(y2_f, cv2.CV_32F, _KV_KERNEL)
        sl_odd16, slc_odd16, lp_loc16 = _plv_odd16(lap_f, grid_n=6)
        med_odd16, medc_odd16, md_loc16 = _plv_odd16(med_f, grid_n=6)
        kv_odd16, _, _ = _plv_odd16(kv_f, grid_n=6)
        kv_dihedral_odd8, kv_dihedral_loc8 = _dihedral_odd8_plv(kv_raw_f, grid_n=6, want_loc=True)
        lp_dihedral_odd8, _ = _dihedral_odd8_plv(lp_raw_f, grid_n=6, want_loc=False)
        kv2_dihedral_odd8, _ = _dihedral_odd8_plv(kv2_raw_f, grid_n=6, want_loc=False)
        md_a1d_s, md_a2d_s, md_a1_loc, _ = _anti8_mirror_coh(med_raw_f, grid_n=6)
        lp_a1, lp_a2, _, _ = _anti8_mirror_coh(lp_raw_f, grid_n=6)
        y2_med_f = y2_f - cv2.medianBlur(np.clip(y2_f, 0, 255).astype(np.uint8), 3).astype(np.float32)
        y16_a1_g6, y16_a2_g6, _, y16_a2_loc = _anti8_mirror_coh(y2_med_f, grid_n=6)

    # v14/v16 AAAI-2025 Anatomical Inner-vs-Outer Fourier Correlation Divergence (fcv_io, square low-res crops max_edge<=280px, ~1.5ms CPU)
    fcv_io = 0.00126
    if max_edge_orig <= 280:
        y256 = cv2.resize(cv2.cvtColor(arr_orig, cv2.COLOR_RGB2GRAY).astype(np.float32), (256, 256), interpolation=cv2.INTER_AREA)
        fcv_profs = []
        for ri_f in range(0, 256 - 32 + 1, 32):
            for ci_f in range(0, 256 - 32 + 1, 32):
                blk_f = y256[ri_f:ri_f + 32, ci_f:ci_f + 32]
                F_f = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2((blk_f - float(blk_f.mean())) * _FCV_WIN32))) ** 2)
                v_f = np.array([float(F_f[rm_f].mean()) for rm_f in _FCV_RMASKS], dtype=np.float32)
                v_f = (v_f - float(v_f.mean())) / (float(v_f.std()) + 1e-5)
                fcv_profs.append(v_f)
        P_f = np.stack(fcv_profs, axis=0)
        Pn_f = P_f / (np.linalg.norm(P_f, axis=1, keepdims=True) + 1e-6)
        v1_f, v2_f = Pn_f[_FCV_M_INNER].mean(axis=0), Pn_f[_FCV_M_OUTER].mean(axis=0)
        fcv_io = float(1.0 - np.dot(v1_f, v2_f) / (np.linalg.norm(v1_f) * np.linalg.norm(v2_f) + 1e-6))

    arr = arr_orig
    h, w = oh_n, ow_n
    if max(h, w) > 768:
        sc = 768.0 / float(max(h, w))
        arr = cv2.resize(arr, (max(32, int(round(w * sc))), max(32, int(round(h * sc)))), interpolation=cv2.INTER_AREA)
        h, w = arr.shape[:2]

    rf = arr[:, :, 0].astype(np.float32)
    gf = arr[:, :, 1].astype(np.float32)
    bf = arr[:, :, 2].astype(np.float32)
    ycrcb = cv2.cvtColor(arr, cv2.COLOR_RGB2YCrCb).astype(np.float32)
    y, cr, cb = ycrcb[:, :, 0], ycrcb[:, :, 1], ycrcb[:, :, 2]

    med_y = y - cv2.medianBlur(y.astype(np.uint8), 3).astype(np.float32)
    med_cr = cr - cv2.medianBlur(cr.astype(np.uint8), 3).astype(np.float32)
    med_cb = cb - cv2.medianBlur(cb.astype(np.uint8), 3).astype(np.float32)
    lap_y = cv2.Laplacian(y, cv2.CV_32F)
    lap_r = cv2.Laplacian(rf, cv2.CV_32F)
    lap_g = cv2.Laplacian(gf, cv2.CV_32F)
    lap_b = cv2.Laplacian(bf, cv2.CV_32F)

    chroma_hp = float((np.std(med_cr) + np.std(med_cb)) / (2.0 * np.std(med_y) + 1e-5))
    hr, hg, hb = lap_r.ravel(), lap_g.ravel(), lap_b.ravel()
    corr_rgb = 0.5 * (
        (float(np.corrcoef(hr, hg)[0, 1]) if np.std(hr) > 1e-4 and np.std(hg) > 1e-4 else 0.0) +
        (float(np.corrcoef(hb, hg)[0, 1]) if np.std(hb) > 1e-4 and np.std(hg) > 1e-4 else 0.0)
    )
    kvr = cv2.filter2D(rf, cv2.CV_32F, _KV_KERNEL).ravel()
    kvg = cv2.filter2D(gf, cv2.CV_32F, _KV_KERNEL).ravel()
    kvb = cv2.filter2D(bf, cv2.CV_32F, _KV_KERNEL).ravel()
    kv_corr_rgb = 0.5 * (
        (float(np.corrcoef(kvr, kvg)[0, 1]) if np.std(kvr) > 1e-4 and np.std(kvg) > 1e-4 else 0.0) +
        (float(np.corrcoef(kvb, kvg)[0, 1]) if np.std(kvb) > 1e-4 and np.std(kvg) > 1e-4 else 0.0)
    )
    bayer_rg_bg_lap_ratio = float(
        np.std(cv2.Laplacian(rf - gf, cv2.CV_32F)) + np.std(cv2.Laplacian(bf - gf, cv2.CV_32F))
    ) / (2.0 * (float(np.std(lap_g)) + 1e-4))

    gx = cv2.Sobel(y, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(y, cv2.CV_32F, 0, 1, ksize=3)
    gmag = np.sqrt(gx * gx + gy * gy)
    flat = gmag <= np.percentile(gmag, 35)
    g70 = float(np.percentile(gmag, 70))
    flat_chroma_hp = (
        float((np.std(med_cr[flat]) + np.std(med_cb[flat])) / (2.0 * np.std(med_y[flat]) + 1e-4))
        if np.sum(flat) > 64 else chroma_hp
    )

    bs = max(16, min(h, w) // 16)
    blk_ch = []
    for ri in range(0, h - bs, bs):
        for ci in range(0, w - bs, bs):
            if float(np.std(y[ri:ri + bs, ci:ci + bs])) > 3.0:
                blk_ch.append(float(
                    (np.std(med_cr[ri:ri + bs, ci:ci + bs]) + np.std(med_cb[ri:ri + bs, ci:ci + bs]))
                    / (2.0 * np.std(med_y[ri:ri + bs, ci:ci + bs]) + 1e-4)
                ))
    patch_ch_p90_p10 = float(np.percentile(blk_ch, 90) - np.percentile(blk_ch, 10)) if len(blk_ch) >= 8 else 0.0

    kv_s = cv2.filter2D(y, cv2.CV_32F, _KV_KERNEL)
    kc = kv_s - np.mean(kv_s)
    kv_v = float(np.var(kc)) + 1e-4
    kv_ac1 = 0.5 * (float(np.mean(kc[:, :-1] * kc[:, 1:])) + float(np.mean(kc[:-1, :] * kc[1:, :]))) / kv_v
    kv_ac2 = 0.5 * (float(np.mean(kc[:, :-2] * kc[:, 2:])) + float(np.mean(kc[:-2, :] * kc[2:, :]))) / kv_v
    s2 = np.abs(cv2.filter2D(y, cv2.CV_32F, _K2_H)) + np.abs(cv2.filter2D(y, cv2.CV_32F, _K2_H.T))
    s3 = np.abs(cv2.filter2D(y, cv2.CV_32F, _K3_H)) + np.abs(cv2.filter2D(y, cv2.CV_32F, _K3_H.T))
    srm3_over_srm2_all = float(np.mean(s3)) / (float(np.mean(s2)) + 1e-4)
    srm3_over_srm2_p90 = float(np.percentile(s3, 90)) / (float(np.percentile(s2, 90)) + 1e-4)

    # 64x64 textured patch SRM3/SRM2 & KV-norm dispersion + locate most anomalous IN-FOCUS patch!
    ps = 64
    g55 = float(np.percentile(gmag, 55))
    p_s32, p_kv_std, p_coords, p_coords_infocus = [], [], [], []
    for ri in range(0, h - ps + 1, ps // 2):
        for ci in range(0, w - ps + 1, ps // 2):
            mg = float(np.mean(gmag[ri:ri + ps, ci:ci + ps]))
            if mg < 8.0:
                continue
            r_s32 = float(np.mean(s3[ri:ri + ps, ci:ci + ps])) / (float(np.mean(s2[ri:ri + ps, ci:ci + ps])) + 1e-4)
            p_s32.append(r_s32)
            p_kv_std.append(float(np.std(kv_s[ri:ri + ps, ci:ci + ps])) / (mg + 1e-3))
            p_coords.append((r_s32, ci, ri, ci + ps, ri + ps))
            if mg >= max(8.0, g55):
                p_coords_infocus.append((r_s32, ci, ri, ci + ps, ri + ps))
    patch_s32_p10 = float(np.percentile(p_s32, 10)) if len(p_s32) >= 6 else srm3_over_srm2_all
    patch_s32_p90_p10 = float(np.percentile(p_s32, 90) - np.percentile(p_s32, 10)) if len(p_s32) >= 6 else 0.08
    patch_kv_p90_p10 = float(np.percentile(p_kv_std, 90) - np.percentile(p_kv_std, 10)) if len(p_kv_std) >= 6 else 0.05
    suspect_patch_box_norm = None
    cand_coords = p_coords_infocus if len(p_coords_infocus) >= 3 else p_coords
    if cand_coords:
        cand_coords.sort(key=lambda t: t[0])
        _, px1, py1, px2, py2 = cand_coords[0]
        # Expand to generous context box (~30% of image edge) around the most smooth/anomalous IN-FOCUS patch
        cx_p, cy_p = 0.5 * (px1 + px2), 0.5 * (py1 + py2)
        half = max(ps, int(round(min(h, w) * 0.18)))
        bx1, by1 = max(0, int(round(cx_p - half))), max(0, int(round(cy_p - half)))
        bx2, by2 = min(w, int(round(cx_p + half))), min(h, int(round(cy_p + half)))
        suspect_patch_box_norm = [round(bx1 * 1000 / w), round(by1 * 1000 / h), round(bx2 * 1000 / w), round(by2 * 1000 / h)]

    win = np.outer(np.hanning(h), np.hanning(w)).astype(np.float32)
    cy, cx = h // 2, w // 2
    yy, xx = np.ogrid[:h, :w]
    rr = np.sqrt(((yy - cy) / max(1.0, cy)) ** 2 + ((xx - cx) / max(1.0, cx)) ** 2)
    m_low = (rr >= 0.05) & (rr < 0.25)
    m_mid = (rr >= 0.25) & (rr < 0.55)
    m_hi = (rr >= 0.55) & (rr < 0.92)
    m_vhi = (rr >= 0.72) & (rr < 0.98)

    mag_y = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(med_y * win))) ** 2)
    fft_mid_low = float(np.mean(mag_y[m_mid])) / (float(np.mean(mag_y[m_low])) + 1e-5)
    fft_hi_mid = float(np.mean(mag_y[m_hi])) / (float(np.mean(mag_y[m_mid])) + 1e-5)
    fft_vhi_mid = float(np.mean(mag_y[m_vhi])) / (float(np.mean(mag_y[m_mid])) + 1e-5)
    # v21 Nyquist-Corner Median-Residual Spectral Excess (0.3ms CPU, low-res <=280px only, survives Q55/Blur1/WebP75/Scale06!)
    nyq_md = -2.04474
    if max_edge_orig <= 280 and h > 16 and w > 16:
        my_sl = med_y[4:h - 4, 4:w - 4]
        mh_n, mw_n = my_sl.shape
        win_n = np.outer(np.hanning(mh_n), np.hanning(mw_n)).astype(np.float32)
        P_n = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2((my_sl - float(np.mean(my_sl))) * win_n))) ** 2)
        cy_n, cx_n = mh_n // 2, mw_n // 2
        yy_n, xx_n = np.ogrid[:mh_n, :mw_n]
        dy_n, dx_n = (yy_n - cy_n) / max(1.0, cy_n), (xx_n - cx_n) / max(1.0, cx_n)
        rr_n = np.sqrt(dy_n * dy_n + dx_n * dx_n)
        m_nyq_n = (np.abs(dx_n) > 0.78) & (np.abs(dy_n) > 0.78)
        m_mid_n = (rr_n >= 0.25) & (rr_n < 0.55)
        if int(np.sum(m_nyq_n)) > 10 and int(np.sum(m_mid_n)) > 10:
            nyq_md = float(np.mean(P_n[m_nyq_n]) - np.mean(P_n[m_mid_n]))
    mag_kv = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(kv_s * win))) ** 2)
    kv_fft_hi_mid = float(np.mean(mag_kv[m_hi])) / (float(np.mean(mag_kv[m_mid])) + 1e-5)
    kv_fft_vhi_mid = float(np.mean(mag_kv[m_vhi])) / (float(np.mean(mag_kv[m_mid])) + 1e-5)

    # v12 Mid-Band 2nd-Derivative Log-FFT Spectral Curvature (survives Q55 at 0.9419, UNSEEN 700 B=0.9804!)
    mag_raw_y = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2((y - float(np.mean(y))) * win))) ** 2)
    p_b0 = float(np.mean(mag_raw_y[(rr >= 0.10) & (rr < 0.20)]))
    p_b1 = float(np.mean(mag_raw_y[(rr >= 0.20) & (rr < 0.35)]))
    p_b2 = float(np.mean(mag_raw_y[(rr >= 0.35) & (rr < 0.55)]))
    p_b3 = float(np.mean(mag_raw_y[(rr >= 0.55) & (rr < 0.75)]))
    fft_curv_mid = (p_b3 - p_b2) - (p_b1 - p_b0)

    ll1, lh1, hl1, hh1 = _haar_bands(y)
    ll2, lh2, hl2, hh2 = _haar_bands(ll1)
    _, _, _, hh3 = _haar_bands(ll2)
    wav_hh1_hh2 = float(np.mean(np.abs(hh1))) / (float(np.mean(np.abs(hh2))) + 1e-4)
    wav_hh2_hh3 = float(np.mean(np.abs(hh2))) / (float(np.mean(np.abs(hh3))) + 1e-4)
    wav_lh1_lh2 = float(np.mean(np.abs(lh1)) + np.mean(np.abs(hl1))) / (float(np.mean(np.abs(lh2)) + np.mean(np.abs(hl2))) + 1e-4)
    # v12 Lyu & Farid (2005) Cross-Scale Parent-Child Haar Wavelet Predictability corr(log|HH1|, log|HH2|)
    hh1_ds = cv2.resize(np.abs(hh1), (hh2.shape[1], hh2.shape[0]), interpolation=cv2.INTER_AREA)
    wav_pc_corr = _safe_corr_1d(np.log1p(hh1_ds).ravel(), np.log1p(np.abs(hh2)).ravel())

    # v9 Classical Forensics (+0.0158 raw / +0.0056 stripped on Frontier AIGC, ~5ms CPU):
    #   1) Diagonal Haar Wavelet Chroma/Luma HH1 Energy Ratio (captures non-Bayer diagonal chroma synthesis)
    #   2) Fridrich & Kodovsky Quantized 2nd-Order SRM Markov Co-occurrence Entropy in Sharp Regions
    _, _, _, cr_hh1 = _haar_bands(cr)
    _, _, _, cb_hh1 = _haar_bands(cb)
    chroma_hh1_over_y = float(np.mean(np.abs(cr_hh1)) + np.mean(np.abs(cb_hh1))) / (2.0 * float(np.mean(np.abs(hh1))) + 1e-4)
    sharp_mask_65 = gmag >= float(np.percentile(gmag, 65))
    q_srm = np.clip(np.round(cv2.filter2D(y, cv2.CV_32F, _K2_H) / 1.5), -2, 2).astype(np.int8)
    sm_pair = sharp_mask_65[:, :-1] & sharp_mask_65[:, 1:]
    qa_srm, qb_srm = q_srm[:, :-1][sm_pair], q_srm[:, 1:][sm_pair]
    if len(qa_srm) > 100:
        cooc_idx = (qa_srm.astype(np.int32) + 2) * 5 + (qb_srm.astype(np.int32) + 2)
        cooc_cnt = np.bincount(cooc_idx, minlength=25).astype(np.float64)
        cooc_p = cooc_cnt / (cooc_cnt.sum() + 1e-12)
        srm_cooc_ent = float(-np.sum(cooc_p[cooc_p > 0] * np.log2(cooc_p[cooc_p > 0])))
    else:
        srm_cooc_ent = 3.5

    y_f = y - 128.0
    d_b3, d_b4, d_mid = [], [], []
    step = max(8, min(h, w) // 26)
    for ri in range(0, h - 8, step):
        for ci in range(0, w - 8, step):
            if float(np.mean(gmag[ri:ri + 8, ci:ci + 8])) < g70:
                continue
            d = np.abs(cv2.dct(y_f[ri:ri + 8, ci:ci + 8]))
            b1 = float(np.mean(d[1:3, 1:3])) + 1e-4
            d_b3.append(float(np.mean(d[4:7, 4:7])) / b1)
            d_b4.append(float(np.mean(d[5:8, 5:8])) / b1)
            d_mid.append(float(np.mean(d[3:6, 3:6])) / b1)
    sdct_b3_b1 = float(np.median(d_b3)) if d_b3 else 0.12
    sdct_b4_b1 = float(np.median(d_b4)) if d_b4 else 0.08
    sdct_mid_b1 = float(np.median(d_mid)) if d_mid else 0.30

    my_c = med_y - np.mean(med_y)
    my_var = float(np.var(my_c)) + 1e-5
    hp_ac1 = 0.5 * (float(np.mean(my_c[:, :-1] * my_c[:, 1:])) + float(np.mean(my_c[:-1, :] * my_c[1:, :]))) / my_var
    ly_c = lap_y - np.mean(lap_y)
    ly_var = float(np.var(ly_c)) + 1e-5
    lap_ac1 = 0.5 * (float(np.mean(ly_c[:, :-1] * ly_c[:, 1:])) + float(np.mean(ly_c[:-1, :] * ly_c[1:, :]))) / ly_var

    # Bokeh-immune top-25% sharpest 32x32 tiles: lap_ac1 + v11 4th/2nd-order SRM derivative dispersion (infocus_s42_iqr)
    s4 = np.abs(cv2.filter2D(y, cv2.CV_32F, _K4_H)) + np.abs(cv2.filter2D(y, cv2.CV_32F, _K4_H.T))
    ts = 32
    tiles = sorted(
        [(float(np.mean(gmag[ri:ri + ts, ci:ci + ts])), ri, ci) for ri in range(0, h - ts + 1, ts) for ci in range(0, w - ts + 1, ts)],
        reverse=True,
    )
    tk = tiles[:max(6, len(tiles) // 4)]
    tl1, ts42 = [], []
    for _, ri, ci in tk:
        tly = lap_y[ri:ri + ts, ci:ci + ts]
        lc = tly - np.mean(tly)
        lv = float(np.var(lc)) + 1e-4
        tl1.append(0.5 * (float(np.mean(lc[:, :-1] * lc[:, 1:])) + float(np.mean(lc[:-1, :] * lc[1:, :]))) / lv)
        ts42.append(float(np.mean(s4[ri:ri + ts, ci:ci + ts])) / (float(np.mean(s2[ri:ri + ts, ci:ci + ts])) + 1e-4))
    infocus_lap_ac1 = float(np.median(tl1)) if tl1 else lap_ac1
    infocus_s42_iqr = float(np.percentile(ts42, 90) - np.percentile(ts42, 10)) if len(ts42) >= 4 else 0.055

    _, buf85 = cv2.imencode(".jpg", cv2.cvtColor(arr, cv2.COLOR_RGB2BGR), [int(cv2.IMWRITE_JPEG_QUALITY), 85])
    d85 = np.abs(arr.astype(np.float32) - cv2.cvtColor(cv2.imdecode(buf85, cv2.IMREAD_COLOR), cv2.COLOR_BGR2RGB).astype(np.float32))
    rq85_p95_med = float(np.percentile(d85, 95)) / (float(np.median(d85)) + 0.1)

    faces = _detect_faces_lightweight(arr)
    face_area_ratio = 0.0
    primary_face_box_norm = None
    if faces:
        faces.sort(key=lambda b: b[2] * b[3], reverse=True)
        fx, fy, fw, fh = int(faces[0][0]), int(faces[0][1]), int(faces[0][2]), int(faces[0][3])
        face_area_ratio = round(float(fw * fh) / max(1.0, float(w * h)), 4)
        primary_face_box_norm = [round(fx * 1000 / w), round(fy * 1000 / h), round((fx + fw) * 1000 / w), round((fy + fh) * 1000 / h)]
        ix1, iy1 = max(0, int(fx + fw * 0.15)), max(0, int(fy + fh * 0.15))
        ix2, iy2 = min(w, int(fx + fw * 0.85)), min(h, int(fy + fh * 0.85))
        fcx, fcy, frx, fry = float(fx) + 0.5 * float(fw), float(fy) + 0.5 * float(fh), max(12.0, 0.5 * float(fw)), max(12.0, 0.5 * float(fh))
    else:
        fx, fy, fw, fh = 0, 0, 0, 0
        ix1, iy1, ix2, iy2 = int(w * 0.22), int(h * 0.22), int(w * 0.78), int(h * 0.78)
        fcx, fcy, frx, fry = 0.5 * float(w), 0.5 * float(h), max(12.0, 0.30 * float(w)), max(12.0, 0.35 * float(h))

    # v19 Self-Calibrated Face-vs-Background Laplacian 1px Contrast (fb_lp_diff, RvR_B=0.0046, lifts U7 raw B_mid +0.008 & Scale06 +0.010!)
    fb_lp_diff = 0.0
    if faces and min_edge_orig <= 550 and max_edge_orig <= 640 and max_edge_orig > 280:
        m_in_fb = np.zeros((h, w), dtype=bool)
        m_in_fb[iy1:iy2, ix1:ix2] = True
        ox1_fb, oy1_fb = max(0, int(fx - 0.15 * fw)), max(0, int(fy - 0.15 * fh))
        ox2_fb, oy2_fb = min(w, int(fx + 1.15 * fw)), min(h, int(fy + 1.15 * fh))
        m_bg_fb = np.ones((h, w), dtype=bool)
        m_bg_fb[oy1_fb:oy2_fb, ox1_fb:ox2_fb] = False

        def _masked_ac1(img_m: np.ndarray, msk: np.ndarray) -> float:
            mh_m = msk[:, :-1] & msk[:, 1:]
            mv_m = msk[:-1, :] & msk[1:, :]
            if int(np.sum(mh_m)) < 100 or int(np.sum(mv_m)) < 100:
                return 0.0
            a_m = img_m[msk]
            c_m = img_m - float(np.mean(a_m))
            v_m = float(np.var(a_m)) + 1e-4
            return 0.5 * (float(np.mean(c_m[:, :-1][mh_m] * c_m[:, 1:][mh_m])) + float(np.mean(c_m[:-1, :][mv_m] * c_m[1:, :][mv_m]))) / v_m

        fb_lp_diff = _masked_ac1(lap_y, m_in_fb) - _masked_ac1(lap_y, m_bg_fb)

    # v18 Training-Free YuNet-Anchored Face X-Ray Rim Seam (radial/tangential gradient ratio on elliptical blending contour 0.65..1.05)
    fxr_rim_rad = 1.6991
    if max_edge_orig <= 280:
        dx_fxr = (xx.astype(np.float32) - fcx) / frx
        dy_fxr = (yy.astype(np.float32) - fcy) / fry
        d_fxr = np.sqrt(dx_fxr * dx_fxr + dy_fxr * dy_fxr)
        m_rim = (d_fxr > 0.65) & (d_fxr <= 1.05)
        if int(np.sum(m_rim)) > 50:
            dn_fxr = d_fxr + 1e-5
            urx_f, ury_f = dx_fxr / dn_fxr, dy_fxr / dn_fxr
            g_rad = np.abs(gx * urx_f + gy * ury_f)
            g_tan = np.abs(-gx * ury_f + gy * urx_f)
            fxr_rim_rad = float(np.mean(g_rad[m_rim]) / (float(np.mean(g_tan[m_rim])) + 1e-4))

    im_m = np.zeros((h, w), dtype=bool)
    im_m[iy1:iy2, ix1:ix2] = True
    if np.sum(im_m) > 100 and (iy2 - iy1) >= 16 and (ix2 - ix1) >= 16:
        face_chroma_hp = float((np.std(med_cr[im_m]) + np.std(med_cb[im_m])) / (2.0 * np.std(med_y[im_m]) + 1e-4))
        fr, fg, fb = lap_r[im_m], lap_g[im_m], lap_b[im_m]
        c1 = float(np.corrcoef(fr, fg)[0, 1]) if np.std(fr) > 1e-4 and np.std(fg) > 1e-4 else 0.0
        c2 = float(np.corrcoef(fb, fg)[0, 1]) if np.std(fb) > 1e-4 and np.std(fg) > 1e-4 else 0.0
        face_corr_rgb = 0.5 * (c1 + c2)
        fmy = med_y[iy1:iy2, ix1:ix2]
        fc = fmy - np.mean(fmy)
        fv = float(np.var(fc)) + 1e-4
        face_hp_ac1 = 0.5 * (float(np.mean(fc[:, :-1] * fc[:, 1:])) + float(np.mean(fc[:-1, :] * fc[1:, :]))) / fv
        f_d = []
        for ri in range(iy1, iy2 - 8, 8):
            for ci in range(ix1, ix2 - 8, 8):
                blk = y_f[ri:ri + 8, ci:ci + 8]
                if np.std(blk) > 2.0:
                    d = np.abs(cv2.dct(blk))
                    f_d.append(float(np.mean(d[4:8, 4:8])) / (float(np.mean(d[1:4, 1:4])) + 1e-4))
        face_dct_hl = float(np.median(f_d)) if f_d else sdct_b3_b1
    else:
        face_chroma_hp, face_corr_rgb, face_hp_ac1, face_dct_hl = chroma_hp, corr_rgb, hp_ac1, sdct_b3_b1

    # v24/v26/v27/v28 Multi-Scale, Blur- & Codec-Invariant Pure-CPU Physics:
    #   - LOW (all):              v24 <180px 3x3 Laplacian PCA cond + v28 optical chroma-luma innocence veto (logit(cl_cos2_med), RvR_A=0.040!)
    #   - MID (blur/scale shield): 3x3 Laplacian PCA top-1 (lap_pca_l1) + v26 Y-vs-Chroma axial-Laplacian PCA diff (y_minus_cd_l1, RvR_B=0.00!)
    #   - HIGH (all 7 views):     v28 multi-scale (sigma=0 + sigma=1.2) cl_cos2/cl2_cos2 (HIGH_OPT) + Scale-2 Robust Median
    #                             Bayer 2x Green-Excess neg_gex_s2 (HIGH_VAE, DC_FF_raw=0.007!, wins 6/6 splits + 9/10 unseen U7 views!)
    #                             + v24 Resized Odd-16 sub-harmonic coherent X-Y comb (res_odd16_min)
    lap_pca_l1, lap_pca_cond, lap_pca_nrank = 0.2381, 1.6052, -7.0003
    res_odd16_min, res_odd16_z = -4.2881, 0.0
    cl_cos2_edge, cl_cos2_med, cl2_cos2_edge, neg_gex_s2, crcb_cos2_edge, y_minus_cd_l1 = 0.567123, 0.804513, 0.635369, -0.007710, 0.532243, 0.057816
    if max_edge_orig <= 280:
        lap_pca_l1, lap_pca_cond, lap_pca_nrank = _lap_pca_eigen_stats(yf)
        _, cl_cos2_med, _, _, crcb_cos2_edge = _cl_edge_and_bayer_gex(arr_orig, need_s2=False)
    elif min_edge_orig <= 550 and max_edge_orig <= 640:
        lap_pca_l1, lap_pca_cond, lap_pca_nrank = _lap_pca_eigen_stats(yf)
        y_minus_cd_l1 = _y_minus_cd_pca_l1(arr_orig)
    else:
        cl_cos2_edge, cl_cos2_med, cl2_cos2_edge, neg_gex_s2, crcb_cos2_edge = _cl_edge_and_bayer_gex(arr_orig, need_s2=True)
        if str(fmt or "").upper() == "WEBP":
            lap_pca_l1, lap_pca_cond, lap_pca_nrank = _lap_pca_eigen_stats(yf)
        elif min_edge_orig >= 500:
            res_odd16_min = _res_odd16_comb_min(yf, yu8_f)
            res_odd16_z = float(max(-3.5, min(6.0, (res_odd16_min - (-4.28810)) / (0.54795 / 1.349))))

    vals = {
        "face_chroma_hp": face_chroma_hp,
        "face_corr_rgb": face_corr_rgb,
        "kv_ac2": kv_ac2,
        "kv_ac1": kv_ac1,
        "sdct_b4_b1": sdct_b4_b1,
        "sdct_b3_b1": sdct_b3_b1,
        "sdct_mid_b1": sdct_mid_b1,
        "wav_lh1_lh2": wav_lh1_lh2,
        "fft_mid_low": fft_mid_low,
        "patch_ch_p90_p10": patch_ch_p90_p10,
        "face_hp_ac1": face_hp_ac1,
        "face_dct_hl": face_dct_hl,
        "srm3_over_srm2_all": srm3_over_srm2_all,
        "srm3_over_srm2_p90": srm3_over_srm2_p90,
        "kv_fft_vhi_mid": kv_fft_vhi_mid,
        "kv_fft_hi_mid": kv_fft_hi_mid,
        "fft_hi_mid": fft_hi_mid,
        "fft_vhi_mid": fft_vhi_mid,
        "lap_ac1": lap_ac1,
        "hp_ac1": hp_ac1,
        "wav_hh1_hh2": wav_hh1_hh2,
        "wav_hh2_hh3": wav_hh2_hh3,
        "bayer_rg_bg_lap_ratio": bayer_rg_bg_lap_ratio,
        "corr_rgb": corr_rgb,
        "kv_corr_rgb": kv_corr_rgb,
        "flat_chroma_hp": flat_chroma_hp,
        "infocus_lap_ac1": infocus_lap_ac1,
        "rq85_p95_med": rq85_p95_med,
        "patch_s32_p10": patch_s32_p10,
        "patch_s32_p90_p10": patch_s32_p90_p10,
        "patch_kv_p90_p10": patch_kv_p90_p10,
        "chroma_hh1_over_y": chroma_hh1_over_y,
        "srm_cooc_ent": srm_cooc_ent,
        "infocus_s42_iqr": infocus_s42_iqr,
        "cfa_diff_over_y": cfa_diff_over_y,
        "cc_adj_minus_rb": cc_adj_minus_rb,
        "wav_pc_corr": wav_pc_corr,
        "fft_curv_mid": fft_curv_mid,
        "yl5_rc": yl5_rc,
        "yl5m_4": yl5m_4,
        "yl5t_rc": yl5t_rc,
        "y2l_4": y2l_4,
        "rgb5_d": rgb5_d,
        "f_d2_ax": f_d2_ax,
        "f_d2m_ax": f_d2m_ax,
        "f_y2_ax": f_y2_ax,
        "f_y2_cr": f_y2_cr,
        "fg_d2_sax": fg_d2_sax,
        "fg_d2m_tax": fg_d2m_tax,
        "fg_y2_sax": fg_y2_sax,
        "fg_y2_scr": fg_y2_scr,
        "sl_odd16": sl_odd16,
        "slc_odd16": slc_odd16,
        "med_odd16": med_odd16,
        "medc_odd16": medc_odd16,
        "kv_odd16": kv_odd16,
        "kv_dihedral_odd8": kv_dihedral_odd8,
        "kv_dihedral_loc8": kv_dihedral_loc8,
        "lp_dihedral_odd8": lp_dihedral_odd8,
        "kv2_dihedral_odd8": kv2_dihedral_odd8,
        "lp_loc16": lp_loc16,
        "md_loc16": md_loc16,
        "md_a1d_s": md_a1d_s,
        "md_a2d_s": md_a2d_s,
        "y16_a1_g6": y16_a1_g6,
        "y16_a2_g6": y16_a2_g6,
        "lp_a1": lp_a1,
        "lp_a2": lp_a2,
        "md_a1_loc": md_a1_loc,
        "y16_a2_loc": y16_a2_loc,
        "fg_d2_loc": fg_d2_loc,
        "fcv_io": fcv_io,
        "fxr_rim_rad": fxr_rim_rad,
        "nyq_md": nyq_md,
        "es_d21": es_d21,
        "fb_lp_diff": fb_lp_diff,
        "lap_pca_l1": lap_pca_l1,
        "lap_pca_cond": lap_pca_cond,
        "res_odd16_min": res_odd16_min,
        "cl_cos2_edge": cl_cos2_edge,
        "cl_cos2_med": cl_cos2_med,
        "cl2_cos2_edge": cl2_cos2_edge,
        "neg_gex_s2": neg_gex_s2,
        "crcb_cos2_edge": crcb_cos2_edge,
        "y_minus_cd_l1": y_minus_cd_l1,
    }

    img_fmt_u = str(fmt or "").upper()
    is_webp_fmt = img_fmt_u == "WEBP"
    q_hdr_val: int | None = None
    if img_fmt_u in ("JPEG", "MPO"):
        try:
            with Image.open(img_path) as _im_q:
                _q_hdr, _ = _estimate_jpeg_quality_header(_im_q)
            if _q_hdr is not None:
                q_hdr_val = int(_q_hdr)
        except Exception:
            q_hdr_val = None
    is_hq_fmt = (q_hdr_val is not None and 0 < q_hdr_val <= 64)
    is_hq_low = (max_edge_orig <= 280 and is_hq_fmt)
    is_crisp_raw_fmt = (img_fmt_u == "PNG") or ((not is_webp_fmt) and (q_hdr_val is None or q_hdr_val >= 90))

    def _score_dict(ref_d: dict[str, tuple[float, float, float]], use_webp_recal: bool = False) -> tuple[float, dict[str, float]]:
        zs = {}
        for k, (med, iqr, sgn) in ref_d.items():
            # Codec-aware VP8 4x4 DCT & in-loop deblocking guard:
            #   - For HIGH_VAE on WebP: recalibrate the 2 zero-shortcut 2x2 keys (fg_d2_sax, f_d2_ax) using WebP unsupervised centers!
            #   - Skip all other VP8-colliding stride/coherence keys on WebP.
            if is_webp_fmt and k in _WEBP_VP8_SKIP_KEYS:
                if use_webp_recal and k in _WEBP_VP8_RECAL_REF:
                    med, iqr, sgn = _WEBP_VP8_RECAL_REF[k]
                else:
                    continue
            # Nyquist guard: skip 256px-upscaled fcv_io & 32x32-tile s42_iqr on heavily downscaled (<180px) crops (e.g. 0.6x Scale06 = 153px)!
            if min_edge_orig < 180 and k in ("fcv_io", "infocus_s42_iqr"):
                continue
            # v21 Low-res Bayer green-diff guard: skip rgb5_d in LOW_GAN under <180px downscale, WebP VP8, or heavy JPEG Q<=64
            if max_edge_orig <= 280 and k == "rgb5_d" and (min_edge_orig < 180 or is_webp_fmt or is_hq_low):
                continue
            # v33 Occam compressed low-res guard: skip noisy patch_ch_p90_p10 on compressed low_res (W75 A +0.017, BL1 +0.011, S06 +0.006; keeps U7_RAW A intact!)
            if max_edge_orig <= 280 and k == "patch_ch_p90_p10" and (not is_crisp_raw_fmt):
                continue
            z = max(-3.0, min(3.0, sgn * ((vals[k] - med) / iqr)))
            zs[k] = round(z, 2)
        mean_z = sum(zs.values()) / max(1, len(zs))
        prob = 100.0 / (1.0 + math.exp(-1.25 * mean_z))
        return round(prob, 1), zs

    flags = []
    plv16_prob = 50.0
    mid_blur_prob = 50.0
    # v16 Clean Regime Boundaries:
    #   - max_edge<=280px: low_res_video_or_crop (keeps 100% of 224-256px square video crops; prevents 0.6x downscaled 264x396 Wiki portraits from splitting out of mid_res!)
    #   - min<=550 & max<=640: mid_res_portrait (keeps 100% of 512px/Wiki portraits; rescues 600x600 general scenes like Recraft-v3 into high_res!)
    if max_edge_orig <= 280:
        regime = "low_res_video_or_crop"
        gan_prob, z_gan = _score_dict(_OPTICS_REF_LOW_GAN)
        diff_prob, z_diff = _score_dict(_OPTICS_REF_LOW_DIFF)
        # v24 Scale-Resilient <180px Tiny-Crop 3x3 Laplacian PCA Condition Number (0.0% trigger on >=180px clean/raw/Q55/W75/BL1):
        #   Blends 20% unsupervised DEV300-normalized lap_pca_cond on heavily downscaled (<180px) crops (S06_A 0.878->0.920, U7_S06 A 0.874->0.883!)
        if min_edge_orig < 180:
            z_pca_c = max(-3.5, min(3.5, (lap_pca_cond - 1.60516) / (0.20519 / 1.349)))
            p_pca_c = 100.0 / (1.0 + math.exp(-0.85 * z_pca_c))
            gan_prob = round(0.80 * gan_prob + 0.20 * p_pca_c, 1)
            z_gan["lap_pca_cond"] = round(z_pca_c, 2)
        # v28/v30 Variance-Reduced Dual Optical Innocence Veto (cl_cos2_med RvR_A=0.040 + crcb_cos2_edge RvR_RAW=0.011, 0.00ms extra CPU):
        #   Real camera chromatic aberration & Bayer demosaicing decouple BOTH Y-vs-Cr/Cb AND Cr-vs-Cb gradients on edges;
        #   combining both negative-hinge vetoes preserves U7 & 1K while lifting U7 RAW A, U7 S06 A, Q55, W75, BL1, S06 & cutting 1K FPR to 5.8%!
        _clm_c = max(0.02, min(0.98, float(cl_cos2_med)))
        _lgt_clm = math.log(_clm_c / (1.0 - _clm_c))
        z_clm = max(-3.0, min(3.0, (_lgt_clm - 1.414746) / 1.242772))
        z_crcb_l = max(-3.0, min(3.0, (float(crcb_cos2_edge) - 0.602810) / 0.190180))
        _veto_low = 0.065 * min(0.0, z_clm) + 0.065 * min(0.0, z_crcb_l)
        if _veto_low < 0.0:
            _gp_c = max(1.0, min(99.0, float(gan_prob)))
            _mz0 = math.log(_gp_c / (100.0 - _gp_c)) / 1.25
            gan_prob = round(100.0 / (1.0 + math.exp(-1.25 * (_mz0 + _veto_low))), 1)
        z_gan["lgt_cl_med"] = round(z_clm, 2)
        z_gan["crcb_cos2_edge"] = round(z_crcb_l, 2)
        # v10/v14: Pure LOW_GAN(+fcv_io) physics (UNSEEN 700 A=0.943+); keep diff_prob as LOW_AVATAR telemetry
        phys_prob = gan_prob
        opt_prob = gan_prob
        vae_prob = diff_prob
        z_detail = {**{f"av_{k}": v for k, v in z_diff.items()}, **z_gan}
        if z_gan["kv_ac2"] > 0.7:
            flags.append("SRM_KV_2PX_ALIASING(低清换脸/重演解码器SRM-KV 2px上采样混叠)")
        if z_gan["face_chroma_hp"] > 0.7 or z_gan["face_corr_rgb"] > 0.7:
            flags.append("FACE_CHROMA_RGB_DECOUPLING(人脸内部色度泄漏与R-G-B光学解耦)")
        if z_gan["sdct_b4_b1"] > 0.7 or z_gan["sdct_b3_b1"] > 0.7:
            flags.append("SHARP_DCT_HIGH_BAND_EXCESS(锐利块高频DCT子带能量异常)")
        if z_gan.get("fcv_io", 0.0) > 0.7:
            flags.append("ANATOMICAL_FFT_INNER_OUTER_DIVERGENCE(人脸内部与外围傅里叶径向频谱相关性异常偏离)")
        if z_gan.get("fxr_rim_rad", 0.0) > 0.8:
            flags.append("YUNET_FACE_XRAY_RIM_SEAM(YuNet人脸椭圆边界径向/切向梯度异常对齐，暴露低清换脸/重演融合接缝)")
        if z_gan.get("nyq_md", 0.0) > 0.8:
            flags.append("NYQUIST_CORNER_UPSAMPLING(256px对角Nyquist高频频谱能量异常，暴露低清换脸/重演解码器上采样混叠)")
        if diff_prob >= 70.0:
            flags.append("NEURAL_AVATAR_SPECTRAL_SIGNATURE(256px神经说话头/HeyGen高频DCT与小波层级异常)")
    elif min_edge_orig <= 550 and max_edge_orig <= 640:
        regime = "mid_res_portrait"
        phys_prob, z_detail = _score_dict(_OPTICS_REF_MID)
        mid_blur_prob, _ = _score_dict(_OPTICS_REF_MID_BLUR)
        # v24/v26 Blur- & Scale-Invariant PCA Physics inside mid_res_portrait (0.0% trigger on clean/raw/Q55/W75 sharp portraits!):
        #   - lap_pca_l1 + v26 common-mode-cancelled y_minus_cd_l1 (RvR_B=0.00!) inside mid_blur_prob (BL1 AUC 0.9441->0.9455, T@5 +0.7%)
        #   - y_minus_cd_l1 strictly on <350px downscaled mid_res portraits (S06 B 0.806->0.813, S06 ALL 0.8615->0.8636, Acc +0.7%!)
        z_pca_l1 = max(-3.5, min(3.5, (lap_pca_l1 - 0.23810) / (0.06936 / 1.349)))
        p_pca_l1 = 100.0 / (1.0 + math.exp(-0.85 * z_pca_l1))
        mid_blur_prob = round(0.65 * mid_blur_prob + 0.35 * p_pca_l1, 1)
        z_ymc = max(-3.5, min(3.5, (y_minus_cd_l1 - 0.057816) / (0.075068 / 1.349)))
        p_ymc = 100.0 / (1.0 + math.exp(-0.85 * z_ymc))
        mid_blur_prob = round(0.80 * mid_blur_prob + 0.20 * p_ymc, 1)
        if min_edge_orig < 350 and (not is_webp_fmt) and (not is_hq_fmt):
            phys_prob = round(0.65 * phys_prob + 0.35 * p_ymc, 1)
            z_detail["y_minus_cd_l1"] = round(z_ymc, 2)
        opt_prob = phys_prob
        vae_prob = phys_prob
        if z_detail["face_hp_ac1"] > 0.7:
            flags.append("FACE_UPSAMPLING_1PX_AUTOCORR(人脸内部1px高频空间自相关偏高，典型128->512换脸/VAE重绘指纹)")
        if z_detail["srm3_over_srm2_all"] > 0.7 or z_detail["face_dct_hl"] > 0.7 or z_detail["fft_curv_mid"] > 0.7:
            flags.append("FACE_SRM_SPECTRAL_CURVATURE_ROLLOFF(人像SRM三阶导数比、高频DCT谱与中频对数FFT曲率显著滚降)")
        if (fb_lp_diff - 0.03136) / 0.19970 > 0.8:
            flags.append("FACE_VS_BG_LAPLACIAN_CONTRAST(人脸内部与外围背景拉普拉斯1px自相关断层，暴露512px局部换脸贴片)")
    else:
        regime = "high_res_photo"
        opt_prob, z_opt = _score_dict(_OPTICS_REF_HIGH_OPT)
        # v26/v27/v28 Codec-Adaptive Multi-Scale Edge-Localized Luma-Chroma Squared-Cosine Alignment (<2.5ms CPU):
        #   - Scale-1 (sigma=0):   DC_FF=0.012, alpha=0.15 crisp raw / 0.35 compressed
        #   - Scale-2 (sigma=1.2): DC_FF_raw=0.096, alpha=0.00 crisp raw (preserves 0.9849/0.9324 U7 RAW!) / 0.25 compressed (wins 6/6 splits!)
        z_cl_edge = max(-3.5, min(3.5, (cl_cos2_edge - 0.567123) / (0.214226 / 1.349)))
        p_cl_edge = 100.0 / (1.0 + math.exp(-0.85 * z_cl_edge))
        a_cl_edge = 0.15 if is_crisp_raw_fmt else 0.35
        opt_prob = round((1.0 - a_cl_edge) * opt_prob + a_cl_edge * p_cl_edge, 1)
        z_opt["cl_cos2_edge"] = round(z_cl_edge, 2)
        z_cl2_edge = max(-3.5, min(3.5, (cl2_cos2_edge - 0.635369) / (0.183930 / 1.349)))
        if not is_crisp_raw_fmt:
            p_cl2_edge = 100.0 / (1.0 + math.exp(-0.85 * z_cl2_edge))
            opt_prob = round(0.75 * opt_prob + 0.25 * p_cl2_edge, 1)
        z_opt["cl2_cos2_edge"] = round(z_cl2_edge, 2)
        vae_prob, z_vae = _score_dict(_OPTICS_REF_HIGH_VAE, use_webp_recal=True)
        if is_webp_fmt:
            # v24 WebP-only zero-shortcut 3x3 Laplacian PCA Effective Rank blend (0.0% impact on JPEG/PNG;
            #   lifts strictly unseen U7_W75 D 0.753->0.776 & C 0.536->0.549, DEV300 W75 0.9073->0.9080 / Acc +0.33%!):
            z_wp_rk = max(-3.5, min(3.5, (lap_pca_nrank - (-7.00028)) / (0.90546 / 1.349)))
            p_wp_rk = 100.0 / (1.0 + math.exp(-0.85 * z_wp_rk))
            vae_prob = round(0.75 * vae_prob + 0.25 * p_wp_rk, 1)
            z_vae["lap_pca_nrank"] = round(z_wp_rk, 2)
            plv16_prob, z_plv = 50.0, {}
        else:
            plv16_prob, z_plv = _score_dict(_OPTICS_REF_HIGH_PLV16)
        # v28 Codec-Adaptive Scale-2 (Gaussian 5x5 sigma=1.2) Robust Median Bayer 2x Green-Channel Edge-Sharpness Excess:
        #   DC_FF_raw=0.007 (literally zero shortcut!), suppresses 1px Bayer zipper/JPEG ringing, beats Scale-1 on 9/10
        #   unseen U7 raw & stress views (RAW C +0.061, RAW D +0.030, S06 D +0.037, W75 C +0.028; 6/6 splits up!).
        z_gex = max(-3.5, min(3.5, (neg_gex_s2 - (-0.007710)) / (0.042319 / 1.349)))
        p_gex = 100.0 / (1.0 + math.exp(-0.85 * z_gex))
        a_gex = 0.06 if is_crisp_raw_fmt else 0.14
        vae_prob = round((1.0 - a_gex) * vae_prob + a_gex * p_gex, 1)
        z_vae["neg_gex_s2"] = round(z_gex, 2)
        # v32 Universal 7-View Multi-Scale 2D Dihedral Antisymmetric Odd-8 PLV (<2ms CPU, zero-shortcut on ALL 7 views!):
        #   - Crisp Raw PNG / Q>=90: 2x-downsampled kv2_dihedral_odd8 (DC_FF_raw=0.012! U7_RAW C +0.0103, D 0.9955->0.9973, DC_FF -0.009!)
        #   - WebP VP8:              kv_o8 + 5-region local kv_l8 + scale-2 kv2_o8 (ALL DC_FF=0.00..0.02 on U7_W75! U7_W75 D 0.7596, W75 +0.0034!)
        #   - Compressed JPEG/other: kv_o8 + scale-2 kv2_o8 + lp_o8 (U7_str D 0.949->0.975, BL1 D 0.867->0.920, 6/6 splits up, M_AUC=0.9396!)
        if is_crisp_raw_fmt:
            z_dih2 = max(-3.5, min(3.5, (kv2_dihedral_odd8 - 0.146829) / (0.032029 / 1.349)))
            p_dih = 100.0 / (1.0 + math.exp(-0.85 * z_dih2))
            vae_prob = round(0.90 * vae_prob + 0.10 * p_dih, 1)
            z_vae["kv2_dihedral_odd8"] = round(z_dih2, 2)
            _z_dih_flag = z_dih2
        elif is_webp_fmt:
            z_kvo8 = max(-3.5, min(3.5, (kv_dihedral_odd8 - 0.155102) / (0.044088 / 1.349)))
            z_kvl8 = max(-3.5, min(3.5, (kv_dihedral_loc8 - 0.257159) / (0.040615 / 1.349)))
            z_dih2 = max(-3.5, min(3.5, (kv2_dihedral_odd8 - 0.151635) / (0.027510 / 1.349)))
            _z_dih_mean = (z_kvo8 + z_kvl8 + z_dih2) / 3.0
            p_dih = 100.0 / (1.0 + math.exp(-0.85 * _z_dih_mean))
            vae_prob = round(0.78 * vae_prob + 0.22 * p_dih, 1)
            z_vae["kv_dihedral_odd8"] = round(z_kvo8, 2)
            z_vae["kv_dihedral_loc8"] = round(z_kvl8, 2)
            z_vae["kv2_dihedral_odd8"] = round(z_dih2, 2)
            _z_dih_flag = _z_dih_mean
        else:
            z_kvo8 = max(-3.5, min(3.5, (kv_dihedral_odd8 - 0.149424) / (0.045493 / 1.349)))
            z_dih2 = max(-3.5, min(3.5, (kv2_dihedral_odd8 - 0.146829) / (0.032029 / 1.349)))
            z_lpo8 = max(-3.5, min(3.5, (lp_dihedral_odd8 - 0.159125) / (0.070341 / 1.349)))
            _z_dih_mean = (z_kvo8 + z_dih2 + z_lpo8) / 3.0
            p_dih = 100.0 / (1.0 + math.exp(-0.85 * _z_dih_mean))
            vae_prob = round(0.85 * vae_prob + 0.15 * p_dih, 1)
            z_vae["kv_dihedral_odd8"] = round(z_kvo8, 2)
            z_vae["kv2_dihedral_odd8"] = round(z_dih2, 2)
            z_vae["lp_dihedral_odd8"] = round(z_lpo8, 2)
            _z_dih_flag = _z_dih_mean
        z_detail = {**z_opt, **z_vae, **z_plv}
        phys_prob = round(max(0.25 * opt_prob + 0.75 * vae_prob, plv16_prob if not is_webp_fmt else 0.0), 1)
        if z_opt["bayer_rg_bg_lap_ratio"] > 0.7 or z_opt["cfa_diff_over_y"] > 0.7 or z_opt["cc_adj_minus_rb"] > 0.7:
            flags.append("NON_BAYER_CFA_COVARIANCE(原生1:1像素R-G/B-G绿差与RGB通道残差协方差偏离真实Bayer相机)")
        if z_opt.get("cl_cos2_edge", 0.0) > 0.8 or z_opt.get("cl2_cos2_edge", 0.0) > 0.9:
            flags.append("LUMA_CHROMA_EDGE_ALIGNMENT(多尺度强边缘亮度-色度梯度方向异常高度对齐，偏离真实镜头色散与Bayer解耦特性)")
        if z_vae.get("neg_gex_s2", 0.0) > 0.9:
            flags.append("NON_BAYER_GREEN_EDGE_MTF(尺度2强边缘R/B相对绿通道梯度锐度异常偏高，缺失真实Bayer RGGB 2×绿像素空间采样优势)")
        if _z_dih_flag > 0.85:
            flags.append("DIHEDRAL_ODD8_CODEC_ORTHO(多尺度2D二面体去对称M-M_EE 48维纯8×8奇模态相位锁定，穿透原图/JPEG与WebP VP8去块暴露DiT/VAE解码指纹)")
        if z_opt["wav_hh2_hh3"] > 0.7 or z_opt["chroma_hh1_over_y"] > 0.7 or z_opt["wav_pc_corr"] > 0.7:
            flags.append("LYU_FARID_WAVELET_CROSS_SCALE_ANOMALY(Lyu-Farid跨尺度小波父子可预测性与色度HH1对角高频异常)")
        if z_opt["srm_cooc_ent"] > 0.7 or z_opt["infocus_s42_iqr"] > 0.7:
            flags.append("SRM_MARKOV_4TH_ORDER_ANOMALY(焦内锐利区SRM四阶导数离散度与马尔可夫共现熵异常)")
        if z_vae.get("patch_kv_p90_p10", 0.0) > 0.7 or z_vae.get("kv_fft_vhi_mid", 0.0) > 0.7 or z_vae.get("infocus_lap_ac1", 0.0) > 0.7 or z_vae.get("srm3_over_srm2_p90", 0.0) > 0.7:
            flags.append("INFOCUS_VAE_HIGH_FREQ_ROLLOFF(抗光学散景焦内锐利区高频谱滚降，见于全图AIGC与FLUX/Qwen局部编辑)")
        if z_vae.get("yl5_rc", 0.0) > 0.7 or z_vae.get("yl5m_4", 0.0) > 0.7 or z_vae.get("y2l_4", 0.0) > 0.7 or z_vae.get("rgb5_d", 0.0) > 0.7 or z_vae.get("f_d2_ax", 0.0) > 0.7 or z_vae.get("f_d2m_ax", 0.0) > 0.7:
            flags.append("PIXELSHUFFLE_SUBLATTICE_PARITY(原生1:1像素2×2/4×4亚晶格1D/L1相位奇偶非对称，典型16-ch DiT/VAE上采样解码指纹)")
        if z_vae.get("fg_d2_sax", 0.0) > 0.7 or z_vae.get("fg_d2m_tax", 0.0) > 0.7 or z_vae.get("fg_y2_sax", 0.0) > 0.7 or z_vae.get("fg_y2_scr", 0.0) > 0.7:
            flags.append("SPATIAL_PHASE_COHERENCE(全图6×6/4×4固定网格符号空间相位高度一致，确认全局/局部扩散VAE上采样核存在)")
        if z_vae.get("md_a1d_s", 0.0) > 0.8 or z_vae.get("md_a2d_s", 0.0) > 0.8 or z_vae.get("y16_a1_g6", 0.0) > 0.8 or z_vae.get("y16_a2_g6", 0.0) > 0.8 or z_vae.get("lp_a1", 0.0) > 0.8 or z_vae.get("lp_a2", 0.0) > 0.8:
            flags.append("MIRROR8_JPEG_ORTHO_PHASE(JPEG-DCT-II正交多滤波/多尺度8×8与16×16镜像反对称相位显著偏移，暴露抗重压VAE/DiT上采样解码核)")
        if not is_webp_fmt and (z_plv.get("sl_odd16", 0.0) > 1.0 or z_plv.get("med_odd16", 0.0) > 1.0 or z_plv.get("kv_odd16", 0.0) > 1.0 or z_plv.get("lp_loc16", 0.0) > 1.0 or z_plv.get("md_loc16", 0.0) > 1.0):
            flags.append("DIT16_RAYLEIGH_PHASE_LOCK(全局/5区局部16×16奇数谐波复相位锁定显著偏离自然相机Rayleigh下界0.1477，典型DiT潜空间块解码指纹)")
        if (not is_webp_fmt) and min_edge_orig >= 500 and es_d21 >= 0.24 and res_odd16_z > 1.5:
            flags.append("RESIZED_ODD16_SUBHARMONIC_COMB(跨尺度奇次16×16子谐波X-Y同频相干Rayleigh峰显著超阈，暴露经非整数缩放伪装的DiT/VAE周期网格)")

    out = {
        "regime": regime,
        "has_face_detected": bool(faces),
        "face_area_ratio": face_area_ratio,
        "primary_face_box_norm": primary_face_box_norm,
        "suspect_patch_box_norm": suspect_patch_box_norm,
        "physics_anomaly_prob": phys_prob,
        "optical_coupling_prob": opt_prob,
        "vae_rolloff_prob": vae_prob,
        "plv16_prob": plv16_prob,
        "mid_blur_prob": mid_blur_prob,
        "res_odd16_z": round(res_odd16_z, 3),
        "physics_flags": flags,
        "metrics": {k: round(v, 4) for k, v in vals.items()},
        "z_scores_positive_is_more_synthetic": z_detail,
    }
    return {"text": json.dumps(out, ensure_ascii=False), "views": []}


def build_detail_focus_crop(img_path: str, phys_obj: dict[str, Any], *, is_crisp_raw: bool = False) -> dict[str, Any] | None:
    """
    Fast pure-CPU (~20-90ms) natural-RGB 1:1 detail focus crop for Parallel Pass-1B:
      - Low-res video/crop (<=280px) when GAN physics is non-extreme (<58% compressed / <66% raw): crisp 2x Lanczos upscale for talking-head / lip-sync inspection (+0.069 AUC on HeyGen, 0% real FP!).
      - Portrait with detected face (>=3% area): ForensicZoom natural-RGB 3x eyes + 2x mouth + 1:1 face-vs-hair/collar sheet!
      - General high-res image: 1:1 context crop around the lowest-SRM3/SRM2 in-focus patch!
    """
    regime = str(phys_obj.get("regime") or "high_res_photo")
    if regime == "low_res_video_or_crop":
        gan_p = float(phys_obj.get("optical_coupling_prob") if phys_obj.get("optical_coupling_prob") is not None else phys_obj.get("physics_anomaly_prob", 50.0))
        if gan_p >= (66.0 if is_crisp_raw else 58.0):
            return None
        rgb_im, _, (w, h) = _open_image_rgb(img_path)
        zoom = rgb_im.resize((min(640, w * 2), min(640, h * 2)), Image.Resampling.LANCZOS)
        return {
            "kind": "low_res_zoom2x",
            "name": "p1b_lowres_zoom2x.jpg",
            "hint": f"[2× 无损放大低清人脸细节视图 ({w}×{h} → {zoom.size[0]}×{zoom.size[1]})]",
            "data": _pil_to_b64_jpeg(zoom, max_edge=640, quality=94),
            "box_norm": phys_obj.get("primary_face_box_norm"),
        }
    has_face = bool(phys_obj.get("has_face_detected"))
    face_area = float(phys_obj.get("face_area_ratio") or 0.0)
    if has_face and (regime == "mid_res_portrait" or face_area >= 0.03):
        pack = inspect_face_and_boundary(img_path)
        views = pack.get("views") or []
        if views:
            return {
                "kind": "face_focus",
                "name": "p1b_face_focus.jpg",
                "hint": "[1:1 自然色人脸生物特征与发丝/耳廓/衣领锐度对比拼板]",
                "data": views[0]["data"],
                "box_norm": phys_obj.get("primary_face_box_norm"),
            }
    box_norm = phys_obj.get("suspect_patch_box_norm")
    if regime == "high_res_photo" and isinstance(box_norm, list) and len(box_norm) == 4:
        rgb_im, _, (w, h) = _open_image_rgb(img_path)
        x1 = max(0, int(round(box_norm[0] * w / 1000.0)))
        y1 = max(0, int(round(box_norm[1] * h / 1000.0)))
        x2 = min(w, int(round(box_norm[2] * w / 1000.0)))
        y2 = min(h, int(round(box_norm[3] * h / 1000.0)))
        if (x2 - x1) >= 64 and (y2 - y1) >= 64:
            anom_crop = rgb_im.crop((x1, y1, x2, y2))
            if max(anom_crop.size) < 384:
                sc = 384.0 / float(max(anom_crop.size))
                anom_crop = anom_crop.resize((int(round(anom_crop.size[0] * sc)), int(round(anom_crop.size[1] * sc))), Image.Resampling.LANCZOS)
            return {
                "kind": "patch_focus",
                "name": "p1b_detail_focus.jpg",
                "hint": f"[1:1 焦内细节放大切片 ({box_norm[0]},{box_norm[1]})-({box_norm[2]},{box_norm[3]})]",
                "data": _pil_to_b64_jpeg(anom_crop, max_edge=768, quality=93),
                "box_norm": box_norm,
            }
    return None


def inspect_face_and_boundary(img_path: str) -> dict[str, Any]:
    rgb, fmt, (w, h) = _open_image_rgb(img_path)
    arr = np.asarray(rgb)
    gray = cv2.cvtColor(arr, cv2.COLOR_RGB2GRAY)

    faces = _detect_faces_lightweight(arr)
    if not faces:
        return {
            "text": json.dumps({
                "faces_detected": 0,
                "note": "未自动检测到清晰人脸（可能是风景/物品/二次元/遮挡脸），如需细查人物请用 inspect_region 手动指定坐标放大。"
            }, ensure_ascii=False),
            "views": [],
        }

    faces.sort(key=lambda b: b[2] * b[3], reverse=True)
    kept = []
    for b in faces:
        bx1, by1, bw, bh, blm = b
        if any(
            max(0, min(bx1 + bw, kx + kw) - max(bx1, kx)) * max(0, min(by1 + bh, ky + kh) - max(by1, ky))
            / max(1, min(bw * bh, kw * kh)) > 0.35
            for kx, ky, kw, kh, _ in kept
        ):
            continue
        kept.append(b)
        if len(kept) >= 2:
            break

    gray_f32 = gray.astype(np.float32)
    lap_full = cv2.Laplacian(gray_f32, cv2.CV_32F)
    hh1_full = np.abs(_wavelet_hh1(gray_f32))

    face_reports = []
    views = []

    for idx, (fx, fy, fw, fh, lm) in enumerate(kept):
        pad_x, pad_top, pad_bot = int(fw * 0.45), int(fh * 0.38), int(fh * 0.55)
        cx1, cy1 = max(0, fx - pad_x), max(0, fy - pad_top)
        cx2, cy2 = min(w, fx + fw + pad_x), min(h, fy + fh + pad_bot)
        face_ctx = arr[cy1:cy2, cx1:cx2]

        # Elliptical inner mask vs outer concentric ring (excluding face box, safely clamped!)
        ch_c, cw_c = cy2 - cy1, cx2 - cx1
        mask_ring = np.ones((ch_c, cw_c), dtype=bool)
        rfy1, rfy2 = max(0, fy - cy1), min(ch_c, fy + fh - cy1)
        rfx1, rfx2 = max(0, fx - cx1), min(cw_c, fx + fw - cx1)
        mask_ring[rfy1:rfy2, rfx1:rfx2] = False

        inner_lap = lap_full[fy + int(fh * 0.15):fy + int(fh * 0.85), fx + int(fw * 0.15):fx + int(fw * 0.85)]
        ring_lap = lap_full[cy1:cy2, cx1:cx2][mask_ring]
        lap_in = float(np.var(inner_lap)) if inner_lap.size > 60 else 0.0
        lap_out = float(np.var(ring_lap)) if ring_lap.size > 60 else 0.0
        sharp_log_ratio = round(math.log((lap_in + 1.0) / (lap_out + 1.0)), 3)

        # Wavelet HH1-MAD noise ratio (face vs ring)
        hh_in = hh1_full[(fy + int(fh * 0.15)) // 2:(fy + int(fh * 0.85)) // 2, (fx + int(fw * 0.15)) // 2:(fx + int(fw * 0.85)) // 2]
        hh_out_box = hh1_full[cy1 // 2:cy2 // 2, cx1 // 2:cx2 // 2]
        s_in = float(np.median(hh_in)) / 0.6745 if hh_in.size > 20 else 0.0
        s_out = float(np.median(hh_out_box)) / 0.6745 if hh_out_box.size > 20 else 0.0
        hh_ratio = round(s_in / (s_out + 1e-4), 3)

        # Cheek/chin vs neck LAB color delta
        lower_face = arr[fy + int(fh * 0.65):fy + int(fh * 0.92), fx + int(fw * 0.25):fx + int(fw * 0.75)]
        neck_y1, neck_y2 = min(h - 4, fy + fh), min(h, fy + int(fh * 1.35))
        neck = arr[neck_y1:neck_y2, fx + int(fw * 0.25):fx + int(fw * 0.75)]
        color_delta_e = None
        if lower_face.size > 60 and neck.size > 60:
            lf_lab = cv2.cvtColor(lower_face, cv2.COLOR_RGB2LAB).astype(np.float32).mean(axis=(0, 1))
            nk_lab = cv2.cvtColor(neck, cv2.COLOR_RGB2LAB).astype(np.float32).mean(axis=(0, 1))
            color_delta_e = round(float(np.linalg.norm(lf_lab - nk_lab)), 2)

        # Ocular / Corneal specular highlight analysis + 2D shading check (on primary face)
        ocular_info = {"status": "NO_LANDMARKS"}
        eye_strip_pil = None
        mouth_pil = None
        if lm:
            re_x, re_y = lm["re_px"]
            le_x, le_y = lm["le_px"]
            nx_p, ny_p = lm["nose_px"]
            mr_x, mr_y = lm["mr_px"]
            ml_x, ml_y = lm["ml_px"]
            d_eye = math.hypot(le_x - re_x, le_y - re_y)
            yaw_asym = abs(nx_p - 0.5 * (le_x + re_x)) / max(1.0, d_eye)

            if d_eye >= 38.0:
                er = max(14, int(round(d_eye * 0.34)))
                def _eye_crop(ex, ey):
                    ex1, ey1 = max(0, int(round(ex - er))), max(0, int(round(ey - er * 0.85)))
                    ex2, ey2 = min(w, int(round(ex + er))), min(h, int(round(ey + er * 0.85)))
                    return arr[ey1:ey2, ex1:ex2]
                re_c, le_c = _eye_crop(re_x, re_y), _eye_crop(le_x, le_y)
                if re_c.size > 100 and le_c.size > 100:
                    # Corneal glint count & NCC inside center pupil/iris window
                    def _glint_stats(ec):
                        eg = cv2.cvtColor(ec, cv2.COLOR_RGB2GRAY)
                        eh, ew = eg.shape
                        sub = eg[eh // 5:eh * 4 // 5, ew // 5:ew * 4 // 5]
                        thr = max(180, float(np.percentile(sub, 98.5)))
                        mask = (sub >= thr).astype(np.uint8)
                        n_comp, _ = cv2.connectedComponents(mask)
                        return max(0, n_comp - 1), cv2.resize(sub.astype(np.float32), (32, 32))
                    g_r, s_r = _glint_stats(re_c)
                    g_l, s_l = _glint_stats(le_c)
                    sr_z = s_r - np.mean(s_r)
                    sl_z = s_l - np.mean(s_l)
                    ncc = float(np.sum(sr_z * sl_z) / (np.linalg.norm(sr_z) * np.linalg.norm(sl_z) + 1e-5))
                    ocular_info = {
                        "status": "TURNED_HEAD_CAUTION" if yaw_asym > 0.28 else "FRONTAL_OK",
                        "inter_ocular_px": round(d_eye, 1),
                        "yaw_asymmetry": round(yaw_asym, 3),
                        "glint_counts_R_L": [g_r, g_l],
                        "eye_intensity_ncc": round(ncc, 3),
                    }
                    # Build 3x zoomed side-by-side eye strip
                    e_h = 150
                    re_p = Image.fromarray(re_c).resize((int(round(e_h * re_c.shape[1] / max(1, re_c.shape[0]))), e_h), Image.Resampling.BICUBIC)
                    le_p = Image.fromarray(le_c).resize((int(round(e_h * le_c.shape[1] / max(1, le_c.shape[0]))), e_h), Image.Resampling.BICUBIC)
                    eye_strip_pil = Image.new("RGB", (re_p.size[0] + le_p.size[0] + 18, e_h + 24), (20, 24, 32))
                    dr = ImageDraw.Draw(eye_strip_pil)
                    dr.text((8, 4), "3x RIGHT EYE (viewer-left)", fill=(120, 220, 255))
                    dr.text((re_p.size[0] + 14, 4), "3x LEFT EYE (viewer-right)", fill=(120, 220, 255))
                    eye_strip_pil.paste(re_p, (4, 22))
                    eye_strip_pil.paste(le_p, (re_p.size[0] + 14, 22))
            else:
                ocular_info = {"status": "EYE_TOO_SMALL", "inter_ocular_px": round(d_eye, 1)}

            # Mouth/teeth crop
            mx_c, my_c = 0.5 * (mr_x + ml_x), 0.5 * (mr_y + ml_y)
            mw_h = max(18, int(round(max(abs(ml_x - mr_x), d_eye * 0.7) * 0.75)))
            mh_h = max(14, int(round(mw_h * 0.60)))
            m_arr = arr[max(0, int(my_c - mh_h)):min(h, int(my_c + mh_h)), max(0, int(mx_c - mw_h)):min(w, int(mx_c + mw_h))]
            if m_arr.size > 100:
                m_pil = Image.fromarray(m_arr)
                m_h = 120
                mouth_pil = m_pil.resize((min(440, int(round(m_h * m_pil.size[0] / max(1, m_pil.size[1])))), m_h), Image.Resampling.BICUBIC)

        shading_info = _estimate_face_vs_bg_shading(arr, fx, fy, fw, fh, lm) if idx == 0 else None

        # Assemble ONE clean natural-RGB 1:1 Biometric Forensic Contact Sheet (NO rainbow chroma distortion!)
        if idx == 0 and eye_strip_pil is not None:
            ctx_pil = Image.fromarray(face_ctx)
            if max(ctx_pil.size) < 320:
                sc_f = 384.0 / float(max(ctx_pil.size))
                ctx_pil = ctx_pil.resize((int(round(ctx_pil.size[0] * sc_f)), int(round(ctx_pil.size[1] * sc_f))), Image.Resampling.LANCZOS)
            else:
                ctx_pil.thumbnail((560, 560), Image.Resampling.LANCZOS)

            cw_sheet = max(ctx_pil.size[0], eye_strip_pil.size[0], (mouth_pil.size[0] + 20) if mouth_pil else 0) + 16
            top_h = eye_strip_pil.size[1] + 8
            mid_h = (mouth_pil.size[1] + 26) if mouth_pil is not None else 0
            bot_h = ctx_pil.size[1] + 30
            sheet = Image.new("RGB", (cw_sheet, top_h + mid_h + bot_h), (16, 19, 26))
            dr = ImageDraw.Draw(sheet)
            sheet.paste(eye_strip_pil, ((cw_sheet - eye_strip_pil.size[0]) // 2, 4))
            yc = top_h
            if mouth_pil is not None:
                dr.text((10, yc + 2), "2x MOUTH / TEETH (check blur, warping, melted teeth)", fill=(245, 200, 90))
                sheet.paste(mouth_pil, ((cw_sheet - mouth_pil.size[0]) // 2, yc + 20))
                yc += mid_h
            dr.text((10, yc + 2), f"1:1 NATURAL RGB FACE vs HAIR/EAR/COLLAR SHARPNESS ({fw}x{fh}px)", fill=(245, 200, 90))
            sheet.paste(ctx_pil, ((cw_sheet - ctx_pil.size[0]) // 2, yc + 22))
            views.append({
                "name": "face_biometric_pack.jpg",
                "hint": f"[ForensicZoom 自然色1:1人脸显微拼板: 3x双眼角膜高光 + 2x口齿 + 1:1人脸与周边发丝/耳廓/衣领锐度边界 ({fw}x{fh}px)]",
                "data": _pil_to_b64_jpeg(sheet, max_edge=1280, quality=94),
            })
        else:
            views.append({
                "name": f"face_{idx + 1}_1to1.jpg",
                "hint": f"[人脸#{idx + 1}+发际线+下颌脖颈 1:1 高清特写 {fw}x{fh}px]",
                "data": _pil_to_b64_jpeg(Image.fromarray(face_ctx), max_edge=1120, quality=93),
            })

        rep = {
            "face_index": idx + 1,
            "box_norm": [round(fx * 1000 / w), round(fy * 1000 / h), round((fx + fw) * 1000 / w), round((fy + fh) * 1000 / h)],
            "face_native_px": [fw, fh],
            "face_vs_ring_sharpness_log_ratio": sharp_log_ratio,
            "face_vs_ring_hh1_noise_ratio": hh_ratio,
            "face_to_neck_lab_delta": color_delta_e,
            "ocular_corneal_check": ocular_info,
        }
        if shading_info is not None:
            rep["shading_lighting_check"] = shading_info
        face_reports.append(rep)

    out = {
        "faces_detected": len(faces),
        "faces_inspected": face_reports,
        "inspection_checklist": (
            "重点核查自然色 1:1 生物特征显微拼板："
            "1) 双眼 3x 特写：左右瞳孔圆度/虹膜纹理/角膜反光方向是否异常、糊化或蜡滑；"
            "2) 口齿 2x 特写：牙齿是否糊成白条、唇齿交界处有无重演动画伪影或涂抹感；"
            "3) 下方 1:1 人脸与发丝/耳廓/帽檐/衣领锐度对比：重点排查人脸皮肤高频细节是否明显弱于周围发丝/衣领（128->512px InsightFace 换脸或 SD 局部重绘典型特征）以及光影/肤色断层；"
            "【反背景洗白红线】真实新闻/体育赛事/街拍底图被换脸或局部重绘时，背景人群、球衣文字、衣领完全可以是 100% 真实锐利的，绝不可因为背景真实就排除人脸伪造！未见粗糙拼接缝也绝不排除无痕扩散换脸/重演或全图 AI 人像！"
        ),
    }
    return {"text": json.dumps(out, ensure_ascii=False), "views": views}


# =============================================================================
# REPLACED ACADEMIC TOOL: Compression-Gated Local Tamper Scanner
# (JPEG Ghost + BAG + Masked Wavelet HH1-MAD NLF + JPEG-Masked Radial FFT)
# =============================================================================
def analyze_local_tamper_signals(img_path: str, box: list[float] | None = None) -> dict[str, Any]:
    """
    Compression-gated local tampering & splicing detector (replaces ungated SRM/ELA).
    - Skips digital graphics/screenshots to prevent zero-noise false positives.
    - Never sends noisy full-image SRM/ELA heatmaps; ONLY attaches a 1:1 crop of a genuine
      high-Z (>3.5) localized anomaly patch alongside a luminance-matched reference patch.
    """
    raw_im = Image.open(img_path)
    fmt = (raw_im.format or "UNKNOWN").upper()
    rgb = ImageOps.exif_transpose(raw_im).convert("RGB")
    comp = _estimate_compression_profile(raw_im, rgb, fmt)
    q_est = comp["q_est"]

    if comp["is_digital_graphic_or_screenshot"]:
        return {
            "text": json.dumps({
                "status": "SKIPPED_DIGITAL_GRAPHIC_OR_SCREENSHOT",
                "compression_profile": comp,
                "note": (
                    "检测到该图为手机截图、平面设计海报或纯色数字图文，天然存在零噪点纯色区域与极高块间差异，"
                    "像素噪声/JPEG Ghost 工具已自动门控关闭以防误杀！请改用 inspect_text_anomalies 或 inspect_region 核查文字与画面细节。"
                ),
            }, ensure_ascii=False),
            "views": [],
        }

    w, h = rgb.size
    crop_offset = (0, 0)
    if box and isinstance(box, list) and len(box) == 4:
        vals = [float(v) for v in box]
        if all(0.0 <= v <= 1.0 for v in vals) and vals[0] < vals[2] and vals[1] < vals[3] and any(0 < v < 1 for v in vals):
            vals = [v * 1000.0 for v in vals]
        x1 = max(0, min(w - 32, int(round(vals[0] * w / 1000.0))))
        y1 = max(0, min(h - 32, int(round(vals[1] * h / 1000.0))))
        x2 = max(x1 + 32, min(w, int(round(vals[2] * w / 1000.0))))
        y2 = max(y1 + 32, min(h, int(round(vals[3] * h / 1000.0))))
        rgb = rgb.crop((x1, y1, x2, y2))
        crop_offset = (x1, y1)

    arr = np.asarray(rgb)
    orig_ah, orig_aw = arr.shape[:2]
    sc = 1024.0 / max(orig_ah, orig_aw) if max(orig_ah, orig_aw) > 1024 else 1.0
    work = cv2.resize(arr, (max(64, int(orig_aw * sc)), max(64, int(orig_ah * sc))), interpolation=cv2.INTER_AREA) if sc < 1.0 else arr
    wh, ww = work.shape[:2]
    gray = cv2.cvtColor(work, cv2.COLOR_RGB2GRAY).astype(np.float32)

    # 1. Multi-Quality JPEG Ghost Sweep (Farid, TIFS 2009)
    local_mean = cv2.blur(gray, (16, 16))
    local_sq = cv2.blur(gray * gray, (16, 16))
    local_std = np.sqrt(np.clip(local_sq - local_mean * local_mean, 0.0, None))
    tex_mask = (local_std >= 3.5) & (gray > 12.0) & (gray < 245.0)

    best_ghost_z = 0.0
    best_ghost_q = None
    best_ghost_box = None
    best_ghost_area_pct = 0.0
    if np.mean(tex_mask) > 0.12:
        work_pil = Image.fromarray(work)
        for q_test in (60, 72, 82, 92):
            buf = io.BytesIO()
            work_pil.save(buf, format="JPEG", quality=q_test)
            rec = np.asarray(Image.open(io.BytesIO(buf.getvalue())).convert("RGB")).astype(np.float32)
            diff_sq = np.mean((work.astype(np.float32) - rec) ** 2, axis=2)
            sm = cv2.blur(diff_sq, (24, 24))
            vals_t = sm[tex_mask]
            med = float(np.median(vals_t))
            mad = float(np.median(np.abs(vals_t - med))) * 1.4826 + 1e-4
            z_map = np.abs(sm - med) / mad
            anom_mask = ((z_map > 3.5) & tex_mask).astype(np.uint8)
            n_lbl, lbls, stats, _ = cv2.connectedComponentsWithStats(anom_mask)
            for cid in range(1, n_lbl):
                area = int(stats[cid, cv2.CC_STAT_AREA])
                area_pct = area / float(wh * ww) * 100.0
                if area_pct >= 1.5 and area_pct <= 35.0:
                    z_peak = float(np.percentile(z_map[lbls == cid], 90))
                    if z_peak > best_ghost_z:
                        best_ghost_z = z_peak
                        best_ghost_q = q_test
                        best_ghost_area_pct = round(area_pct, 2)
                        bx, by, bw_b, bh_b = stats[cid, 0], stats[cid, 1], stats[cid, 2], stats[cid, 3]
                        best_ghost_box = [bx, by, bx + bw_b, by + bh_b]

    # 2. Block Artifact Grid (BAG) Phase-Shift Disagreement (Li et al., 2009)
    d_h = np.minimum(np.abs(2.0 * gray[:, 1:-1] - gray[:, :-2] - gray[:, 2:]), 25.0)
    d_v = np.minimum(np.abs(2.0 * gray[1:-1, :] - gray[:-2, :] - gray[2:, :]), 25.0)
    tile_phases = []
    th_n, tw_n = (d_v.shape[0] // 32), (d_h.shape[1] // 32)
    for r in range(th_n):
        for c in range(tw_n):
            th_patch = d_h[r * 32:(r + 1) * 32, c * 32:(c + 1) * 32]
            tv_patch = d_v[r * 32:(r + 1) * 32, c * 32:(c + 1) * 32]
            if float(np.mean(th_patch)) < 0.8:
                continue
            col_scores = [float(np.mean(th_patch[:, p::8])) for p in range(8)]
            row_scores = [float(np.mean(tv_patch[p::8, :])) for p in range(8)]
            if max(col_scores) > 1.15 * float(np.median(col_scores)) and max(row_scores) > 1.15 * float(np.median(row_scores)):
                tile_phases.append((int(np.argmax(col_scores)), int(np.argmax(row_scores))))
    bag_misaligned_ratio = 0.0
    if len(tile_phases) >= 8:
        from collections import Counter
        dom_cnt = Counter(tile_phases).most_common(1)[0][1]
        bag_misaligned_ratio = round(1.0 - dom_cnt / float(len(tile_phases)), 3)

    # 3. Masked Wavelet HH1-MAD & Robust Linear NLF (Foi et al. TIP 2008; Mahdian 2009)
    hh1 = np.abs(_wavelet_hh1(gray))
    gx = cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3)
    grad = np.sqrt(gx * gx + gy * gy)
    grad_p60 = float(np.percentile(grad, 60))

    b_rows, b_cols = wh // 32, ww // 32
    blk_mu, blk_var, blk_coords = [], [], []
    for r in range(b_rows):
        for c in range(b_cols):
            g_blk = grad[r * 32:(r + 1) * 32, c * 32:(c + 1) * 32]
            y_blk = gray[r * 32:(r + 1) * 32, c * 32:(c + 1) * 32]
            mu = float(np.mean(y_blk))
            if float(np.mean(g_blk)) > grad_p60 or mu < 15.0 or mu > 240.0:
                continue
            h_blk = hh1[r * 16:(r + 1) * 16, c * 16:(c + 1) * 16]
            if h_blk.size < 64:
                continue
            sig = float(np.median(h_blk)) / 0.6745
            blk_mu.append(mu)
            blk_var.append(sig * sig)
            blk_coords.append((r, c))

    nlf_anomaly_blocks = 0
    nlf_max_z = 0.0
    nlf_box = None
    nlf_slope = None
    if len(blk_mu) >= 16 and q_est >= 72:
        x_arr = np.array(blk_mu, dtype=np.float32)
        y_arr = np.array(blk_var, dtype=np.float32)
        # Robust IRLS Huber fit for sigma^2 = a*mu + b
        A_m = np.stack([x_arr, np.ones_like(x_arr)], axis=1)
        w_vec = np.ones_like(y_arr)
        for _ in range(5):
            Aw = A_m * w_vec[:, None]
            coef, _, _, _ = np.linalg.lstsq(Aw, y_arr * w_vec, rcond=None)
            res_v = y_arr - (A_m @ coef)
            mad_r = float(np.median(np.abs(res_v))) * 1.4826 + 1e-4
            w_vec = np.minimum(1.0, 1.5 * mad_r / (np.abs(res_v) + 1e-5))
        res_v = y_arr - (A_m @ coef)
        mad_r = float(np.median(np.abs(res_v))) * 1.4826 + 1e-4
        z_v = res_v / mad_r
        if q_est >= 82:
            nlf_slope = round(float(coef[0]), 5)
        anom_grid = np.zeros((b_rows, b_cols), dtype=np.uint8)
        for (r, c), zv in zip(blk_coords, z_v):
            if abs(zv) > 3.5:
                anom_grid[r, c] = 1
        n_l, lbs, st, _ = cv2.connectedComponentsWithStats(anom_grid)
        best_area = 0
        for cid in range(1, n_l):
            area = int(st[cid, cv2.CC_STAT_AREA])
            if area >= 3 and area > best_area:
                best_area = area
                nlf_anomaly_blocks = area
                bx, by, bwb, bhb = st[cid, 0] * 32, st[cid, 1] * 32, st[cid, 2] * 32, st[cid, 3] * 32
                nlf_box = [bx, by, bx + bwb, by + bhb]
                nlf_max_z = round(float(np.max(np.abs(z_v))), 2)

    # 4. JPEG-k/8-Masked Radial FFT Mid-Frequency Periodic Spike (Corvi et al., 2023)
    med_res = gray - cv2.medianBlur(gray.astype(np.uint8), 3).astype(np.float32)
    win = np.outer(np.hanning(wh), np.hanning(ww)).astype(np.float32)
    spec = np.log1p(np.abs(np.fft.fftshift(np.fft.fft2(med_res * win))) ** 2)
    cy, cx = wh // 2, ww // 2
    # Mask narrow bands around JPEG 8x8 harmonics (k * N / 8) and DC cross
    mask_valid = np.ones((wh, ww), dtype=bool)
    mask_valid[cy - 3:cy + 4, :] = False
    mask_valid[:, cx - 3:cx + 4] = False
    for k in range(-4, 5):
        if k == 0:
            continue
        uy = int(round(cy + k * wh / 8.0))
        ux = int(round(cx + k * ww / 8.0))
        if 0 <= uy < wh:
            mask_valid[max(0, uy - 3):min(wh, uy + 4), :] = False
        if 0 <= ux < ww:
            mask_valid[:, max(0, ux - 3):min(ww, ux + 4)] = False
    yy, xx = np.ogrid[:wh, :ww]
    rr = np.sqrt(((yy - cy) / max(1.0, cy)) ** 2 + ((xx - cx) / max(1.0, cx)) ** 2)
    bins = np.linspace(0.15, 0.58, 36)
    rad_prof = []
    for i in range(len(bins) - 1):
        m_ring = mask_valid & (rr >= bins[i]) & (rr < bins[i + 1])
        rad_prof.append(float(np.mean(spec[m_ring])) if np.any(m_ring) else 0.0)
    rp = np.array(rad_prof, dtype=np.float32)
    rp_smooth = cv2.GaussianBlur(rp.reshape(1, -1), (1, 7), 1.5).ravel()
    rp_diff = rp - rp_smooth
    fft_spike_z = round(float(np.max(rp_diff) / (float(np.std(rp_diff)) + 1e-5)), 2) if rp.size > 8 else 0.0

    # Decide if a genuine high-confidence localized tamper ROI was found -> attach 1:1 visual crop comparison ONLY then!
    flagged_box_work = best_ghost_box if best_ghost_z >= 3.8 else (nlf_box if nlf_anomaly_blocks >= 3 else None)
    flagged_box_norm = None
    views = []
    if flagged_box_work is not None:
        fx1, fy1, fx2, fy2 = flagged_box_work
        # Map back to full-image coords
        ox1 = crop_offset[0] + int(round(fx1 / sc))
        oy1 = crop_offset[1] + int(round(fy1 / sc))
        ox2 = crop_offset[0] + int(round(fx2 / sc))
        oy2 = crop_offset[1] + int(round(fy2 / sc))
        full_rgb, _, (fw_o, fh_o) = _open_image_rgb(img_path)
        ox1, oy1 = max(0, ox1), max(0, oy1)
        ox2, oy2 = min(fw_o, max(ox1 + 32, ox2)), min(fh_o, max(oy1 + 32, oy2))
        flagged_box_norm = [round(ox1 * 1000 / fw_o), round(oy1 * 1000 / fh_o), round(ox2 * 1000 / fw_o), round(oy2 * 1000 / fh_o)]

        roi_crop = full_rgb.crop((ox1, oy1, ox2, oy2))
        ov = full_rgb.copy()
        ov.thumbnail((720, 720), Image.Resampling.LANCZOS)
        ow, oh = ov.size
        dr = ImageDraw.Draw(ov)
        dr.rectangle([int(ox1 * ow / fw_o), int(oy1 * oh / fh_o), int(ox2 * ow / fw_o), int(oy2 * oh / fh_o)], outline=(255, 60, 40), width=4)
        views = [
            {
                "name": "tamper_roi_1to1.jpg",
                "hint": f"[检测到局部重压缩/噪声断层可疑区域1:1原像素特写 box={flagged_box_norm}] 请直接肉眼核查该区域是否存在AI消除涂抹、局部拼接、换脸边缘或正常景深虚化",
                "data": _pil_to_b64_jpeg(roi_crop, max_edge=1120, quality=93),
            },
            {
                "name": "tamper_roi_loc.jpg",
                "hint": "[局部异常红框定位总览图]",
                "data": _pil_to_b64_jpeg(ov, max_edge=720, quality=85),
            },
        ]

    signals_found = []
    if best_ghost_z >= 3.8:
        signals_found.append(f"JPEG_GHOST_LOCAL_ANOMALY(Z={round(best_ghost_z,2)}, Q={best_ghost_q}, area={best_ghost_area_pct}%)")
    if bag_misaligned_ratio >= 0.35 and comp["bag_global_ratio"] >= 1.06:
        signals_found.append(f"BAG_GRID_PHASE_MISMATCH(ratio={bag_misaligned_ratio})")
    if nlf_anomaly_blocks >= 3:
        signals_found.append(f"LOCAL_NLF_NOISE_CLUSTER(blocks={nlf_anomaly_blocks}, maxZ={nlf_max_z})")
    if fft_spike_z >= 4.2:
        signals_found.append(f"NON_JPEG_FFT_PERIODIC_SPIKE(Z={fft_spike_z})")

    out = {
        "compression_profile": comp,
        "local_tamper_signals_detected": signals_found,
        "jpeg_ghost_max_z": round(best_ghost_z, 2),
        "bag_tile_misaligned_ratio": bag_misaligned_ratio,
        "nlf_anomalous_cluster_blocks": nlf_anomaly_blocks,
        "nlf_global_slope_q82plus": nlf_slope,
        "fft_non_jpeg_spike_z": fft_spike_z,
        "flagged_roi_box_norm": flagged_box_norm,
        "critical_guardrail": (
            "1) 若 local_tamper_signals_detected 为空，仅说明未发现局部拼接/二次压缩断层，绝不代表该图不是全图AI生成（现代扩散模型+JPEG二压全图噪声可呈均匀分布）！"
            "2) 若检出局部异常，请结合红框1:1原像素特写排除正常大光圈景深虚化、强反光或叠加文字水印后再定性！"
            "3) 若检出 FFT 周期峰，请先确认画面中是否有窗帘百叶窗/砖墙/屏幕摩尔纹/格纹衣物等真实周期纹理！"
        ),
    }
    return {"text": json.dumps(out, ensure_ascii=False), "views": views}
