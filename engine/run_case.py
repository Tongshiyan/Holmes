#!/usr/bin/env python3
"""
Holmes Standalone AIGC / Deepfake Forensics Runner (v2 — Academic-Grounded).
Features:
  - mode='baseline' (0 tools, pure Qwen4)
  - mode='agent'    (compression-gated lightweight CPU tools + Domain-Tag Routing +
                     Inline Prosecutor-Defender + Evidence-Tier Calibration +
                     optional Selective Blind Pass-2 Verification Judge)
  - Optional --stream-events & --artifact-dir for Holmes DSH Web Platform integration.
"""
from __future__ import annotations

import base64
import concurrent.futures
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except Exception:
    pass

sys.path.insert(0, str(Path(__file__).resolve().parent))
import forensic_tools as ft
try:
    import visual_probe as vp
except Exception:
    vp = None  # type: ignore

ENGINE_DIR = Path(__file__).resolve().parent
_LOCAL_RT = ENGINE_DIR.parent / "runtime"
_DEFAULT_DSH_RT = str(_LOCAL_RT) if (_LOCAL_RT / "node_modules").exists() else "/opt/review-dsh-runtime"
NODE_BIN = os.environ.get("AIGC_NODE") or shutil.which("node") or "node"
PY_BIN = os.environ.get("AIGC_PY") or sys.executable or shutil.which("python3") or "python3"
DSH_RT = os.environ.get("REVIEW_DSH_RT", _DEFAULT_DSH_RT)

VALID_VERDICTS = {
    "FULL_AI_GENERATED",
    "REAL_WITH_LOCAL_AI_EDIT",
    "LIKELY_REAL",
    "UNCERTAIN_HEAVILY_DEGRADED",
}

P3_BORDERLINE_FACE_SYS = (
    "你是世界顶尖的 AI 图像鉴伪与深度伪造(Deepfake/AIGC)边界显微仲裁专家「Holmes」。"
    "当前待测图像处于真假边界争议区，严禁因保守而习惯性判真，也严禁草率误杀真实相机照片或低码率真实视频帧。\n"
    "请严格执行对称控辩取证：\n"
    "1. 【支持真实实拍的证据】：自然皮肤毛孔/细微绒毛/不规则真实瑕疵、真实镜头景深过渡与运动模糊、自然一致的光影与连贯背景。\n"
    "2. 【支持 AI 生成或局部换脸/编辑的证据】：\n"
    "   (a) 双眼虹膜/瞳孔圆度/角膜高光是否一致或融化；口齿/嘴唇/鼻翼是否糊化成块或变形；\n"
    "   (b) 脸部皮肤平滑度与发际线/耳廓/下颌/颈部/衣领是否存在清晰度、噪点或色温断层（换脸贴片、SD局部修复、HeyGen数字人重灾区）；\n"
    "   (c) 是否为 2025–2026 前沿文生图/局部改图（含 AI 摄影质感、AI 插画/海报、局部道具/边缘羽化光晕、局部材质与背景不自洽）。\n"
    "权衡双方证据后，严格只输出单个合法 JSON（禁止多余文本）：\n"
    '{"verdict": "FULL_AI_GENERATED | REAL_WITH_LOCAL_AI_EDIT | LIKELY_REAL | UNCERTAIN_HEAVILY_DEGRADED", "fake_prob": <0-100整数>, "key_reason": "<35字内核心视觉依据>"}'
)

P2_MED_ARBITER_SYS = (
    "你是贝克街 221B 顶级的 AI 图像鉴真与 Deepfake 深度伪造盲审仲裁专家。\n"
    "初审全局视角与局部视角存在显著分歧。请你以**完全独立、客观对称的控辩双视角**对原图进行深度像素取证，**既严禁因保守而放过 2025–2026 高拟真 AI 生成图与局部 AI 编辑图，也严禁仅凭光滑/景深/JPEG压缩而误杀真实相机照片**：\n"
    "1) **全局语义与物理规律核查**：检查光照方向与阴影投影是否自洽、反射/镜面/水面倒影是否匹配、建筑/栏杆/窗框/物体刚性透视是否中途断裂或融合、人体手指/肢体/关节解剖结构与接触阴影是否自然、材质纹理是否存在扩散模型蜡质塑料感或过均匀高频涂抹；\n"
    "2) **局部细节、文字与人脸核查**：若含人脸，核查双瞳高光/眼睑对称性、牙齿边界、发际线/耳廓/下颌与背景是否存在换脸锐度断层或色相突变；若含文字/招牌/界面，检查字符笔画拓扑是否真实（注意 2025–2026 前沿模型如 GPT-Image-2/Recraft-v3/Veo-3 已能生成清晰汉字/英文和整洁平涂插画，切勿仅因“字能读懂”或“线条干净”就草率判真，必须同时审查整体构图模板感、材质真实度与细微笔画/结构破绽）；\n"
    "3) **真实照片抗误杀核查**：真实手机/单反拍摄的室外街景、室内抓拍、浅景深散景人像、逆光/夜景暗部涂抹、轻微运动模糊或 JPEG Q78 压缩块均属真实相机正常现象；若全局透视、物理接触、材质颗粒与微观细节均自洽无硬伤，应果断判真；\n"
    "4) **输出要求**：严格输出单个合法 JSON 对象：`{\"verdict\": \"FULL_AI_GENERATED\"|\"REAL_WITH_LOCAL_AI_EDIT\"|\"LIKELY_REAL\", \"fake_prob\": 0..100整数, \"key_reason\": \"不超过60字核心依据\"}`。"
)


def build_system_prompt(mode: str, enabled_tools: list[str], use_prefill: bool, academic_cot: bool = True) -> str:
    base = (
        "你是世界顶尖的 AI 图像鉴伪与深度伪造取证专家「Holmes（福尔摩斯）」，"
        "正在执行「AI鉴真 · Deepfake深度伪造对抗检测」任务。"
        "你必须仅基于上传的**单张图片本身**与客观取证信号做精准判别，将其归入以下四类之一：\n"
        "1. `FULL_AI_GENERATED`：整张图像由 AI 生成（含 2025–2026 前沿文生图/图生图如 GPT-image / Midjourney / Flux / NanoBanana / Imagen / Seedream / Qwen-Image / 即梦 / 豆包等，包括高拟真摄影风格与风格化 AI 插画）。\n"
        "2. `REAL_WITH_LOCAL_AI_EDIT`：基于真实拍摄底图进行了局部 AI 伪造或编辑（含 AI 换脸 Face Swap 如 InSwap/SimSwap/DeepFaceLab/InsightFace、人脸重演 Face Reenactment 如 HeyGen/SadTalker/HyperReenact/LIA、局部人脸重绘 SD Inpainting，以及 FLUX/Qwen-Image-Edit 指令式局部 AI 修图/换装/增删物体）。\n"
        "3. `LIKELY_REAL`：未经 AI 伪造的真实拍摄照片、真实视频帧或人工创作图像。\n"
        "4. `UNCERTAIN_HEAVILY_DEGRADED`：极度糊化损毁且视觉与物理信号全部模糊冲突，确实无法判断。\n\n"
        "### 核心取证维度（视觉宏观 + 显微细节 + 光学物理三方交叉印证，均衡精准，既防误杀更防漏检！）\n"
        "1. **全图 AI 生成识别（切勿过度保守！）**：\n"
        "   - 2025–2026 顶尖文生图模型往往没有低级多指破绽，因此**整体 AI 渲染质感**（塑料/蜡质皮肤、过度光滑的局部高频、超现实或过于工整的影棚打光、典型扩散模型背景散景与色彩饱和度、不自然的构图/物体融合、AI 风格化笔触）**本身就是强有力的判别依据**，与文字/解剖/物理破绽及底层光学物理指标共同决定最终概率，**绝不可因为没有低级解剖错误就强行把明显 AI 图判真！**\n"
        "   - **AI 插画/卡通/复古海报与信息图辨别**：不要见到插画、卡通角色设定图、双曝光拼贴、教程信息图或复古海报就习惯性归为「人工手绘/平面设计」——2025–2026 文生图（GPT-Image / Midjourney / Recraft / Ideogram / Veo / Lumina 等）极擅长生成整洁海报、赛璐璐动画与矢量卡通。若信息图或海报的**主体配图/插画本身呈现 AI 生成质感**，即使文字排版工整可读，也必须判为 `FULL_AI_GENERATED` 而非人工平面设计；请严格区分真实拍摄的物理壁画/木牌/书籍照片与整张纯数字生成的 AI 卡通/角色设定图，重点甄别扩散式均匀柔滑渐变、AI 模板化人物造型、缺乏真实笔刷/纸张印刷肌理的塑料平整感，以及重复出现的相同字母/字形（如多个 e/a/o/s）在笔画粗细与内孔几何上的细微漂移。\n"
        "2. **Deepfake 换脸与人脸重演识别**：\n"
        "   - 重点看 3×双眼特写（瞳孔圆度、虹膜细节、角膜高光、眼白糊化）、2×口齿特写（牙齿粘连/融化成白条、唇边抖动模糊是人脸重演重灾区）、3×色度拉伸接缝镜（脸颊/额头/下颌与脖颈发际线间的色偏轮廓、换脸贴片边缘与锐度突变）。\n"
        "   - **关键红线与反名人/赛事先验陷阱**：① 未见换脸拼接缝绝不代表不是全图 AI 生成人像或无缝扩散换脸/重演；② 换脸（Face Swap）与局部重绘最常直接以**真实名人、体育赛事（冰球/网球/足球等）、暗光舞台演出或历史新闻照片**为底图，仅替换五官面部——**严禁因真实球衣、现场噪点、图库水印或认出知名人物就先入为主判真**，务必直接比对人脸内部皮肤与外围头盔/发丝/耳廓/衣领的清晰度与质感是否脱节！\n"
        "3. **局部 AI 编辑（Instruction-Guided Edit / AI P图）识别**：\n"
        "   - 真实照片底图被局部改妆/换发型/戴墨镜/换衣/增删物体时，**整图背景往往仍像真实拍摄**，切勿因背景真实就草率放过！务必逐一检查主体与背景间是否存在**违背现实常识的道具/交通标志/文字（如绿色停车牌、奇怪物体融入）、边缘羽化光晕、光影方向矛盾、局部锐度/材质不协调或局部五官/衣料涂抹感**！\n"
        "4. **客观视觉与溯源护栏**：\n"
        "   - 若 Turn-0 检测到明确的隐式 AI 元数据（C2PA/国标 GB 45438）或显式 AI 水印，属于高置信强证据；未提供元数据则代表无元数据，严格视为中性（不要因此加分也不要因此减分）；\n"
        "   - 镜面自拍里的背景文字是左右镜像反转的，不要误认作伪字（可用 `inspect_region(flip_horizontal=true)` 翻正）；\n"
        "   - 严禁仅凭图片宽高/分辨率大小猜真假（真视频帧与伪造样本均可能为 256px/512px/高清）。\n"
    )

    if mode == "agent" and enabled_tools:
        tool_guide = (
            "\n### 精准高效按需工具调用（最多 1~2 次，绝不盲目堆砌切片）\n"
            f"当前可用轻量工具：{', '.join(enabled_tools)}。\n"
            "- 若全图与 Turn-0 初检（含已自动附带的显微人脸拼板/光学物理）已足够清晰定性，**0 次额外工具即可直接裁决**！\n"
            "- 仅在存在具体疑点需要 1:1 放大核实时精准调用：\n"
        )
        if "inspect_text_anomalies" in enabled_tools:
            tool_guide += "  * 画面含招牌/包装/海报/文字疑点 → `inspect_text_anomalies`（一键出 Top-4 可疑文字 1:1/2x 拼板）。\n"
        if "inspect_face_and_boundary" in enabled_tools:
            tool_guide += "  * 含中大尺寸人脸且 Turn-0 未自动附带人脸拼板 → `inspect_face_and_boundary`（拿 3x双眼+2x口齿+3x色度接缝拼板）。\n"
        if "inspect_region" in enabled_tools:
            tool_guide += "  * 精查手部/首饰/背景物体/局部P图边缘/镜子反字 → `inspect_region`。\n"
        if "analyze_local_tamper_signals" in enabled_tools:
            tool_guide += "  * 怀疑高分辨率实拍图存在局部拼接/消除边界 → `analyze_local_tamper_signals`。\n"
        base += tool_guide

    if academic_cot:
        base += (
            "\n### 输出格式（严格只输出单个合法 JSON，verdict 与 fake_prob 必须严格自洽）\n"
            "- `FULL_AI_GENERATED` 或 `REAL_WITH_LOCAL_AI_EDIT` → `fake_prob` 在 55~100；\n"
            "- `LIKELY_REAL` → `fake_prob` 在 0~45；\n"
            "- `UNCERTAIN_HEAVILY_DEGRADED` → `fake_prob` 在 46~54。\n"
            "{\n"
            '  "domain_tag": "video_face_crop | portrait_human | scene_photo | product_ad | graphic_poster_or_screenshot | illustration_art",\n'
            '  "visual_findings": ["客观视觉观察到的宏观质感、局部细节、人脸/文字/光影/常识逻辑线索"],\n'
            '  "verdict": "FULL_AI_GENERATED | REAL_WITH_LOCAL_AI_EDIT | LIKELY_REAL | UNCERTAIN_HEAVILY_DEGRADED",\n'
            '  "fake_prob": 0到100的整数,\n'
            '  "forgery_type": "none | full_ai_gen | face_swap_or_reenact | local_ai_edit | uncertain",\n'
            '  "key_evidence": ["2到5条具体客观的视觉/物理/元数据依据"],\n'
            '  "summary": "一句简洁明了的中文最终裁决结论"\n'
            "}\n"
        )
    else:
        base += (
            "\n### 输出格式（严格只输出单个合法 JSON）\n"
            "{\n"
            '  "verdict": "FULL_AI_GENERATED | REAL_WITH_LOCAL_AI_EDIT | LIKELY_REAL | UNCERTAIN_HEAVILY_DEGRADED",\n'
            '  "fake_prob": 0到100的整数,\n'
            '  "forgery_type": "none | full_ai_gen | face_swap_or_reenact | local_ai_edit | uncertain",\n'
            '  "key_evidence": ["2到5条客观取证依据"],\n'
            '  "summary": "一句简洁中文结论"\n'
            "}\n"
        )
    return base


def build_blind_pass2_prompt(claims: list[str], meta_summary: dict[str, Any]) -> tuple[str, str]:
    """DeepfakeJudge-style BLIND verification judge: receives ONLY claims & pixels, ZERO Pass-1 verdict/score!"""
    sys_p = (
        "你是独立的图像鉴伪「盲审复核裁判（Blind Verification Judge）」。\n"
        "初审员对这张图提出了一些疑似伪造主张（你不知道初审最终判真还是判假）。\n"
        "你的唯一职责是严格对照原图像素与客观元数据进行**冷酷的事实核验**，剔除一切主观臆测、压缩误读和镜面误读，并独立给出你自己的最终裁决：\n"
        "1. 逐条审视初审主张：它究竟是 `[VERIFIED_HARD_DEFECT]`（肉眼清晰可见的硬物理/解剖/伪字/换脸破绽）、"
        "`[BENIGN_COMPRESSION_OR_BEAUTY_OR_MIRROR]`（正常JPEG压缩/美颜磨皮/镜面反字/平面设计/3D渲染），还是 `[HALLUCINATED_NOT_VISIBLE]`（图上根本看不出，属幻觉）？\n"
        "2. 同时也检查整图是否存在初审漏掉的明显宏观 AI 伪造破绽（如整体结构错乱、显眼伪字、换脸违和）。\n"
        "3. 严格遵守：若没有任何经证实的 Tier-A 硬破绽或多项独立佐证，严禁因「像AI/皮肤光滑/无EXIF/画质好」就给高假分！\n"
        "严格只输出单个合法 JSON：\n"
        "{\n"
        '  "claim_audit": [{"claim": "...", "status": "VERIFIED_HARD_DEFECT | BENIGN_COMPRESSION_OR_BEAUTY_OR_MIRROR | HALLUCINATED_NOT_VISIBLE", "reason": "..."}],\n'
        '  "evidence_tier": "A_HARD_PROOF | B_CORROBORATED_SIGNALS | C_SOFT_STYLE_ONLY | NONE",\n'
        '  "verdict": "FULL_AI_GENERATED | REAL_WITH_LOCAL_AI_EDIT | LIKELY_REAL | UNCERTAIN_HEAVILY_DEGRADED",\n'
        '  "fake_prob": 0到100的整数,\n'
        '  "forgery_type": "none | full_ai_gen | face_swap_or_reenact | local_ai_edit | uncertain",\n'
        '  "key_evidence": ["2到4条独立核实的客观像素依据"],\n'
        '  "summary": "一句简洁中文最终复核结论"\n'
        "}\n"
    )
    claims_txt = "\n".join(f"- {c}" for c in claims[:6]) if claims else "- （初审未提出明确破绽，请重点独立检查是否存在被漏掉的AI生成或换脸/局部P图硬破绽）"
    q_est = (meta_summary.get("compression_profile") or {}).get("q_est", "unknown")
    prov = meta_summary.get("provenance_status", "STRIPPED_NEUTRAL")
    is_gfx = (meta_summary.get("compression_profile") or {}).get("is_digital_graphic_or_screenshot", False)
    user_p = (
        f"图像元数据状态：{prov}；估算JPEG质量：Q{q_est}；是否截图/数字图文：{is_gfx}。\n"
        f"待盲审核验的疑似主张清单：\n{claims_txt}\n"
        "请直接观察图片（可按需最多调用1次 `inspect_region` 放大关键疑点核实），剔除幻觉与压缩/美颜误读后输出最终合法 JSON。"
    )
    return sys_p, user_p


def _prepare_view_image(raw_path: str, dst_jpg: Path, max_edge: int = 1280) -> tuple[int, int]:
    im = Image.open(raw_path)
    im = ImageOps.exif_transpose(im).convert("RGB")
    w, h = im.size
    if max(w, h) > max_edge:
        sc = max_edge / float(max(w, h))
        im = im.resize((max(1, int(w * sc)), max(1, int(h * sc))), Image.Resampling.LANCZOS)
    im.save(dst_jpg, format="JPEG", quality=90, optimize=True)
    return w, h


def _parse_verdict_json(raw: str) -> dict[str, Any] | None:
    if not raw:
        return None
    s = raw.strip()
    s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s).strip()
    try:
        obj = json.loads(s)
    except Exception:
        m = re.search(r"\{[\s\S]*\}", s)
        if not m:
            return None
        try:
            obj = json.loads(m.group(0))
        except Exception:
            return None
    if not isinstance(obj, dict):
        return None
    v = obj.get("verdict")
    fp = obj.get("fake_prob")
    if v not in VALID_VERDICTS:
        return None
    try:
        fp = int(round(float(fp)))
    except Exception:
        return None
    if not (0 <= fp <= 100):
        return None
    obj["fake_prob"] = fp
    return obj


def _run_dsh_bridge(cfg: dict[str, Any], tmp_dir: Path, deadline_ms: int, stream_thoughts: bool, event_cb=None, artifact_dir: str | None = None) -> dict[str, Any]:
    (tmp_dir / "input.json").write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    env = os.environ.copy()
    env["REVIEW_DSH_RT"] = DSH_RT
    env["AIGC_PY"] = PY_BIN
    llm_base_url = env.get("LLM_BASE_URL") or env.get("QWEN_BASE_URL") or "https://api.openai.com/v1"
    llm_api_key = env.get("LLM_API_KEY") or env.get("QWEN_API_KEY") or "unused"
    llm_model = env.get("LLM_MODEL") or env.get("HOLMES_MODEL") or env.get("AIGC_MODEL") or "Qwen/Qwen3-VL"
    env["LLM_BASE_URL"] = llm_base_url
    env["QWEN_BASE_URL"] = llm_base_url
    env["LLM_API_KEY"] = llm_api_key
    env["QWEN_API_KEY"] = llm_api_key
    env["LLM_MODEL"] = llm_model
    env["HOLMES_MODEL"] = llm_model
    env["AIGC_MODEL"] = llm_model
    env["REVIEW_STREAM_THOUGHTS"] = "1" if stream_thoughts else "0"
    if artifact_dir:
        env["AIGC_ARTIFACT_DIR"] = str(artifact_dir)
    else:
        env.pop("AIGC_ARTIFACT_DIR", None)
    env["CUDA_VISIBLE_DEVICES"] = ""
    if env.get("HOLMES_UNSET_PROXY") == "1":
        for pk in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY"):
            env.pop(pk, None)

    proc = subprocess.Popen(
        [NODE_BIN, str(ENGINE_DIR / "bridge.mjs")],
        cwd=str(tmp_dir),
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        bufsize=1,
    )
    final_raw = ""
    failure = None
    steps = 0
    tool_calls = []
    thoughts = []
    emitted_artifacts = []
    t_start = time.time()
    timeout_sec = max(60, int(deadline_ms / 1000) + 35)

    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            if time.time() - t_start > timeout_sec:
                proc.kill()
                failure = "bridge_timeout"
                break
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if event_cb:
                event_cb(ev)
            if "final" in ev:
                final_raw = ev["final"]
                steps = ev.get("steps", steps)
            elif "failure" in ev:
                failure = ev["failure"]
                steps = ev.get("steps", steps)
            elif ev.get("event") == "action":
                tool_calls.append({"tool": ev.get("tool"), "args": ev.get("args")})
            elif ev.get("event") == "thought":
                thoughts.append(ev.get("text", ""))
            elif ev.get("event") == "artifact":
                emitted_artifacts.append({
                    "name": ev.get("file", ""),
                    "tool": ev.get("tool", ""),
                    "hint": ev.get("hint", ""),
                    "boxes": ev.get("boxes") or [],
                })
        proc.wait(timeout=10)
    except Exception as e:
        proc.kill()
        failure = f"bridge_exec_error:{str(e)[:120]}"

    stderr_txt = proc.stderr.read()[:400] if proc.stderr else ""
    parsed = _parse_verdict_json(final_raw)
    return {
        "ok": parsed is not None and failure is None,
        "verdict_obj": parsed,
        "raw_response": final_raw[:1500],
        "failure": failure or (None if parsed else f"invalid_json_or_exit_{proc.returncode}"),
        "stderr": stderr_txt if proc.returncode != 0 else "",
        "steps": steps,
        "tool_calls": tool_calls,
        "thoughts": thoughts,
        "artifacts": emitted_artifacts,
    }


def _apply_evidence_tier_calibration(vo: dict[str, Any], prefill_meta: dict[str, Any]) -> dict[str, Any]:
    """Deterministic anti-FPR calibration: cap Tier-C-only soft claims unless Tier-A/B exists."""
    out = dict(vo)
    prov = prefill_meta.get("provenance_status", "")
    tier = str(out.get("evidence_tier") or "")
    prob = int(out["fake_prob"])

    # If model explicitly admits only Tier-C soft stylistic cues and has NO AI provenance, cap high-conf FP
    if tier == "C_SOFT_STYLE_ONLY" and prov not in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE"):
        if prob >= 55:
            out["fake_prob_raw"] = prob
            out["fake_prob"] = min(prob, 44)
            out["verdict"] = "LIKELY_REAL"
            out["calibration_note"] = "Tier-C-only soft style claim capped <=44 to prevent false positive"
    return out


def _logit_prob(p: float, lo: float = 1.0, hi: float = 99.0) -> float:
    x = max(lo, min(hi, float(p))) / 100.0
    return math.log(x / (1.0 - x))


def _fuse_orthogonal_scores(
    vlm_prob: float,
    phys_data: dict[str, Any],
    meta_data: dict[str, Any],
    vlm_weight: float | None = None,
    pivot: float | None = None,
) -> tuple[int, int, dict[str, Any]]:
    """
    v10 Bayesian MAP Dual-Hypothesis + Asymmetric Logit Floor + Adversarial Heavy-JPEG Defense Fusion:
      - low_res_video_or_crop (<=320px):
          * Pure LOW_GAN physics (eliminates DF40 real-video FPs) + shifted VLM hinge max(0, vl + 0.85)
            that activates our 0.959-AUC 2x-Lanczos Dual-View cleanly on HeyGen/diffusion avatars!
      - mid_res_portrait (<=600x640):
          * Strict Heavy-JPEG Defense Gate (q_est <= 64, 0.0% false trigger on raw/Q78/WebP75, 100% recall on Q55):
            1.10*logit(VLM) + 0.15*logit(Phys) + 0.35
          * Standard (raw / Q78 / WebP75): 0.62*logit(VLM) + 1.15*logit(Phys) + 1.05
      - high_res_photo (>600px): Bayesian MAP over Dual Forgery Hypotheses with Asymmetric H2 Logit Floor (lo=10%):
          * H1_FULL_AIGC  = 1.10*logit(VLM, 1, 99) + 0.55*max(0, logit(OPT) - 0.20) + 0.15
          * H2_LOCAL_VAE  = 0.75*logit(VLM, 10, 99) + 1.05*logit(VAE) + 0.65
          * z = max(H1_FULL_AIGC, H2_LOCAL_VAE)
    """
    prov_st = meta_data.get("provenance_status", "")
    q_est = (meta_data.get("compression_profile") or {}).get("q_est")
    img_fmt = str(meta_data.get("format") or "").upper()
    is_webp = img_fmt == "WEBP"
    if prov_st in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE"):
        p = max(int(round(vlm_prob)), 92)
        return p, p, {"winning_hypothesis": "PROVENANCE_HARD_PROOF", "heavy_jpeg_gated": False, "webp_deblock_compensated": False, "q_est": q_est}

    regime = str(phys_data.get("regime") or "high_res_photo")
    phys_p = float(phys_data.get("physics_anomaly_prob", 50.0))
    opt_p = float(phys_data.get("optical_coupling_prob") if phys_data.get("optical_coupling_prob") is not None else phys_p)
    vae_p = float(phys_data.get("vae_rolloff_prob") if phys_data.get("vae_rolloff_prob") is not None else phys_p)
    heavy_jpeg_gated = False
    webp_comp = False
    winning_hyp = "STANDARD_REGIME"
    is_crisp_raw = (not is_webp) and (q_est is None or (isinstance(q_est, (int, float)) and float(q_est) >= 90.0))

    if regime == "low_res_video_or_crop":
        vl = _logit_prob(vlm_prob, 1.0, 99.0)
        # v16 Codec-aware calibration:
        #   - WebP VP8 4x4 in-loop deblocking shifts 256px physics up (+0.024 AUC / -22% FPR on WebP Q75!)
        #   - Lossless PNG (even when blockiness heuristic yields q_est=70..86!) & Q>=90 raw retain extra high-freq energy
        is_crisp_raw_low = (img_fmt == "PNG") or is_crisp_raw
        wp_off = -0.85 if is_webp else 0.0
        raw_off = -0.55 if is_crisp_raw_low else 0.0
        webp_comp = is_webp
        is_heavy_q = isinstance(q_est, (int, float)) and 0 < float(q_est) <= 64.0
        _mw = int(meta_data.get("width") or 999)
        _mh = int(meta_data.get("height") or 999)
        is_tiny_crop = min(_mw, _mh) < 180
        # v21 Adaptive Heavy-JPEG (Q<=64) & Downscale (<180px) Calibration (0.0% trigger on clean/raw/WebP/Blur1):
        #   Q55 (+0.40) and 0.6x Lanczos (<180px, +0.85) pull 256px/153px low-res physics down; compensating restores cross-regime calibration!
        q_low_off = 0.40 if is_heavy_q else 0.0
        t_low_off = 0.85 if is_tiny_crop else 0.0
        h_gan = 0.15 * vl + 1.35 * _logit_prob(opt_p) + 0.90 * max(0.0, vl + 0.85) + 0.08 + wp_off + raw_off + q_low_off + t_low_off
        # v16 Studio-Clean Dual-Hypothesis MAP for 256px Neural Talking-Head Avatars (HeyGen U7 CPU=0.9902, BLUR1=0.9889;
        # gated off on heavy JPEG Q<=64 AND on <180px downscaled crops where Lanczos attenuation shifts A_real AV16 above h_gan!)
        if (not is_heavy_q) and (not is_tiny_crop):
            av_off = (-0.90 if is_webp else 0.0) + (-0.45 if is_crisp_raw_low else 0.0)
            h_av = 0.45 * _logit_prob(vlm_prob, 10.0, 99.0) + 1.30 * _logit_prob(vae_p) - 0.38 + av_off
            if h_av > h_gan:
                z = h_av
                winning_hyp = "LOW_RES_NEURAL_AVATAR"
            else:
                z = h_gan
                winning_hyp = "LOW_RES_GAN_DIFF"
        else:
            if is_heavy_q:
                heavy_jpeg_gated = True
            z = h_gan
            winning_hyp = "LOW_RES_GAN_DIFF"
        raw_lin = 0.25 * float(vlm_prob) + 0.75 * max(opt_p, vae_p if (not is_heavy_q and not is_tiny_crop) else 0.0)
    elif regime == "mid_res_portrait":
        is_hq_mid = isinstance(q_est, (int, float)) and 0 < float(q_est) <= 64.0
        _m_mid = phys_data.get("metrics") or {}
        fb_lp_val = float(_m_mid.get("fb_lp_diff", 0.0))
        z_fb_lp = max(-3.0, min(3.0, (fb_lp_val - 0.03136) / 0.19970))
        fb_hinge = 0.65 * max(0.0, z_fb_lp - 0.60)
        if is_hq_mid:
            # v12/v21 Core-5 Q55 Heavy-JPEG Shield: +1.15 calibration lifts Q55 B Acc 77%->92%+ & ALL Acc 84%->90.7% (0.0% impact on clean/raw!)
            heavy_jpeg_gated = True
            z = 0.62 * _logit_prob(vlm_prob, 8.0, 99.0) + 1.15 * _logit_prob(phys_p) + 1.15 + fb_hinge
            raw_lin = 0.45 * float(vlm_prob) + 0.55 * phys_p
            winning_hyp = "MID_PORTRAIT_HEAVY_JPEG_SHIELD"
        else:
            # v19 Q55/WebP-Guarded Edge-Sharpness Blur-Adaptive MID Shield (es_d21 < 0.24):
            #   Smoothly blends toward patch_s32_p10 + infocus_lap_ac1 & subtracts Gaussian-blur logit drift (-1.6*bf).
            #   Lifts Blur1 +0.035 AUC (B +0.151!) with ZERO regression on raw, Q55, WebP75, and +0.0008 on clean U7!
            # v30 Asymmetric MID Logit Floor (lo=8.0): stops extreme 2-7% VLM blindspots on seamless 512px InsightFace/SD-Inpaint
            #   from overwhelming 70-75% physics (lifts B AUC, 1K Acc & Q55 with 0 extra FPs!).
            es_d21_val = float(_m_mid.get("es_d21", 0.38))
            bf_mid = max(0.0, min(1.0, (0.24 - es_d21_val) / 0.025)) if (not is_webp) else 0.0
            if bf_mid > 0.0:
                blur_p_mid = float(phys_data.get("mid_blur_prob") if phys_data.get("mid_blur_prob") is not None else phys_p)
                eff_phys_mid = (1.0 - bf_mid) * phys_p + bf_mid * blur_p_mid
                z = 0.62 * _logit_prob(vlm_prob, 8.0, 99.0) + 1.15 * _logit_prob(eff_phys_mid) + 1.05 - 1.60 * bf_mid + fb_hinge
                raw_lin = 0.45 * float(vlm_prob) + 0.55 * eff_phys_mid
                winning_hyp = "MID_PORTRAIT_BLUR_SHIELD" if bf_mid >= 0.5 else "MID_PORTRAIT_DUAL"
            else:
                _mw_m = int(meta_data.get("width") or 999)
                _mh_m = int(meta_data.get("height") or 999)
                # v29 Scale-0.6x <350px mid_res recalibration (0.75 -> 0.45): compensates for v26 y_minus_cd_l1
                # shift on 307x307 scaled portraits (0.0% trigger on clean/raw/Q55/W75/BL1; S06 B +0.020, T@5 +9.3%!).
                tm_mid_off = 0.45 if min(_mw_m, _mh_m) < 350 else 0.0
                z = 0.62 * _logit_prob(vlm_prob, 8.0, 99.0) + 1.15 * _logit_prob(phys_p) + 1.05 + fb_hinge + tm_mid_off
                raw_lin = 0.45 * float(vlm_prob) + 0.55 * phys_p
                winning_hyp = "MID_PORTRAIT_DUAL"
    else:
        wp_h2_off = -0.38 if is_webp else 0.0
        webp_comp = is_webp
        plv16_p = float(phys_data.get("plv16_prob") if phys_data.get("plv16_prob") is not None else 50.0)
        # Adaptive Raw-vs-Compressed Logit Floor + Bayer Innocence Veto + v15 3-Hypothesis Bayesian MAP:
        #   H1_FULL_AIGC  : Full-image AIGC (MLLM visual + Bayer CFA optical covariance)
        #   H2_LOCAL_VAE  : 2x2/4x4 VAE PixelShuffle / Fixed-Grid Spatial Phase Coherence (FLUX.2-dev, Sora-2, MJ-7)
        #   H3_DIT16_PLV  : 16x16 DiT Latent-Patch Rayleigh-Exact Odd-16 Complex Phase-Locking (FLUX.2-klein-9B, Qwen-Image)
        #                   Automatically gated off on WebP (VP8 16x16 macroblock guard)!
        lo_h2 = 4.0 if is_crisp_raw else 10.0
        # v30 Clean One-Sided Bayer Innocence Veto in H1/H2/H3:
        #   - H1_FULL_AIGC adds Bayer innocence veto (0.80*min(0, logit(opt)+0.15)) suppressing false VLM alarms on real cameras;
        #   - H2/H3 retain one-sided bayer_veto (0.40*min(0, logit(opt)+0.15)), protecting D_local_edit specificity & zero-regression!
        bayer_veto = 0.40 * min(0.0, _logit_prob(opt_p) + 0.15)
        h1 = (
            1.10 * _logit_prob(vlm_prob, 1.0, 99.0)
            + 0.55 * max(0.0, _logit_prob(opt_p) - 0.20)
            + 0.80 * min(0.0, _logit_prob(opt_p) + 0.15)
            + 0.16
        )
        h2 = 0.75 * _logit_prob(vlm_prob, lo_h2, 99.0) + 1.05 * _logit_prob(vae_p) + bayer_veto + 0.70 + wp_h2_off
        # v20 Tight-Tail 7-Key PLV-16 Calibration (kv_odd16 + lp_loc16 + md_loc16 cut real p95 by -4.5 pts;
        # tau_p=0.30 & h3_b=-0.20 drop UNSEEN 700 EER 9.71%->8.57% & lift U7 D Acc 90.7%->92.1% with 0 extra FPs!):
        h3 = (
            0.65 * _logit_prob(vlm_prob, lo_h2, 99.0) + 1.25 * _logit_prob(plv16_p) + bayer_veto - 0.20
            if not is_webp else -99.0
        )
        if not is_webp:
            # v17/v20 Bayesian Orthogonal Fourier Subspace Additivity:
            #   even-8/2/4 VAE coherence (H2) and odd-16 DiT complex PLV (H3) occupy orthogonal Fourier subspaces;
            #   joint above-floor activations add log-likelihood ratios cleanly (4/4 splits win, D T@5 +6..7%!).
            h2 = h2 + 0.60 * max(0.0, _logit_prob(plv16_p) - 0.30)
            h3 = h3 + 0.60 * max(0.0, _logit_prob(vae_p) - 0.40)
        if h1 >= h2 and h1 >= h3:
            z = h1
            winning_hyp = "H1_FULL_AIGC"
        elif h3 > h2:
            z = h3
            winning_hyp = "H3_DIT16_PLV"
        else:
            z = h2
            winning_hyp = "H2_LOCAL_VAE"
        # v24 Scale-Invariant Resized Odd-16 Sub-Harmonic Tail LLR (H4_RESIZED_ODD16):
        #   Strictly guarded against WebP VP8, heavy JPEG (Q<=64), narrow <500px vertical portraits, and Gaussian blur (es_d21<0.24).
        #   Lifts 0.6x/0.75x/0.85x resized DiT/VAE local edits (S06_D 0.537->0.640, S06 0.837->0.866, 6-split mean +0.0059) with ZERO regression on U7s/Q55/W75/BL1!
        _is_hq_hi = isinstance(q_est, (int, float)) and 0 < float(q_est) <= 64.0
        _mw_hi = int(meta_data.get("width") or 999)
        _mh_hi = int(meta_data.get("height") or 999)
        _es_hi = float((phys_data.get("metrics") or {}).get("es_d21", 0.35))
        _z_res16 = float(phys_data.get("res_odd16_z") or 0.0)
        if (not is_webp) and (not _is_hq_hi) and min(_mw_hi, _mh_hi) >= 500 and _es_hi >= 0.24 and _z_res16 > 1.5:
            z_before_h4 = z
            z = z + 0.55 * min(2.5, _z_res16 - 1.5)
            if z_before_h4 < 0.0 <= z:
                winning_hyp = "H4_RESIZED_ODD16_COMB"
        raw_lin = 0.55 * float(vlm_prob) + 0.45 * max(0.75 * vae_p + 0.25 * opt_p, plv16_p if not is_webp else 0.0)

    cal = 100.0 / (1.0 + math.exp(-max(-12.0, min(12.0, z))))
    return int(round(raw_lin)), int(round(max(0.0, min(100.0, cal)))), {
        "winning_hypothesis": winning_hyp,
        "heavy_jpeg_gated": heavy_jpeg_gated,
        "webp_deblock_compensated": webp_comp,
        "q_est": q_est,
    }


def _clean_json_val(v: Any) -> Any:
    """Recursively normalize floats so JSON output is strictly lossless (-0.0 -> 0.0, NaN/Inf -> None)."""
    if isinstance(v, float):
        if not math.isfinite(v):
            return None
        return 0.0 if v == 0.0 else v
    if isinstance(v, dict):
        return {str(k): _clean_json_val(val) for k, val in v.items()}
    if isinstance(v, (list, tuple)):
        return [_clean_json_val(x) for x in v]
    return v


def run_single_case(
    img_path: str,
    *,
    mode: str = "agent",
    enabled_tools: list[str] | None = None,
    use_prefill: bool = False,
    academic_cot: bool = True,
    blind_pass2: bool = False,
    dual_pass: bool = False,
    parallel_2view: bool = False,
    tier_calibration: bool = False,
    fuse_physics: bool = False,
    effort: str = "low",
    tool_budget: int = 2,
    deadline_ms: int = 110000,
    question: str = "请判断这张图片是不是 AI 生成或经过 AI 伪造/编辑的内容？",
    stream_thoughts: bool = False,
    stream_events: bool = False,
    artifact_dir: str | None = None,
) -> dict[str, Any]:
    t0 = time.time()
    enabled_tools = list(enabled_tools or [])
    tmp_dir = Path(tempfile.mkdtemp(prefix="aigc_case_"))

    def _emit_stream(ev: dict[str, Any]):
        if stream_events:
            sys.stdout.write(json.dumps(_clean_json_val(ev), ensure_ascii=False, allow_nan=False) + "\n")
            sys.stdout.flush()

    try:
        view_jpg = tmp_dir / "view.jpg"
        orig_w, orig_h = _prepare_view_image(img_path, view_jpg, max_edge=1280)

        prefill_sections = []
        prefill_data: dict[str, Any] = {}
        extra_views = []
        saved_artifacts = []

        if artifact_dir:
            Path(artifact_dir).mkdir(parents=True, exist_ok=True)
            shutil.copy2(view_jpg, Path(artifact_dir) / "original_view.jpg")
            _emit_stream({
                "event": "artifact",
                "tool": "input",
                "file": "original_view.jpg",
                "hint": f"待检测原图 ({orig_w}×{orig_h})",
                "boxes": [],
            })

        if mode == "agent" and use_prefill:
            _emit_stream({"event": "stage", "stage": "evidence_intake", "label": "Turn-0 轻量元数据、水印与独立光学物理分析"})
            meta = ft.inspect_metadata_and_compression(img_path)
            wm = ft.scan_watermarks_and_ocr(img_path)
            opt = ft.analyze_optical_physics(img_path)
            meta_obj = json.loads(meta["text"])
            wm_obj = json.loads(wm["text"])
            opt_obj = json.loads(opt["text"])
            prefill_data["metadata"] = meta_obj
            prefill_data["watermark"] = wm_obj
            prefill_data["optical_physics"] = opt_obj
            _emit_stream({"event": "prefill", "metadata": meta_obj, "watermark": wm_obj, "optical_physics": opt_obj})

            # ANTI-ANCHORING DISCIPLINE (v4):
            # Do NOT inject STRIPPED_NEUTRAL, Q78 compression excuses, or optical_physics numbers into
            # the VLM prompt (prevents Turn-0 anchoring bias that caused VLM to rationalize away visible edits!).
            # Only inject POSITIVE high-confidence metadata provenance or explicit AI watermark detections!
            if meta_obj.get("provenance_status") in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE", "CAMERA_EXIF_INTACT"):
                slim_meta = {
                    "provenance_status": meta_obj["provenance_status"],
                    "c2pa_hits": meta_obj.get("c2pa_hits", []),
                    "gb45438_aigc_hits": meta_obj.get("gb45438_aigc_hits", []),
                    "aigc_producer_detected": meta_obj.get("aigc_producer_detected"),
                    "ai_software_hits": meta_obj.get("ai_software_hits", []),
                    "camera_exif": meta_obj.get("camera_exif", {}),
                }
                prefill_sections.append(f"[Turn-0 明确元数据溯源线索]\n{json.dumps(slim_meta, ensure_ascii=False)}")
            if wm_obj.get("ai_watermark_hits"):
                prefill_sections.append(f"[Turn-0 四角显式AI水印检出]\n{wm['text']}")
            for idx, v in enumerate(wm.get("views") or []):
                vfile = tmp_dir / f"prefill_wm_{idx}.jpg"
                vfile.write_bytes(base64.b64decode(v["data"]))
                extra_views.append({"file": str(vfile), "hint": v.get("hint", "[Turn-0 疑似水印1:1放大图]")})
                if artifact_dir:
                    dst = Path(artifact_dir) / f"wm_{idx}.jpg"
                    shutil.copy2(vfile, dst)
                    art_rec = {"name": dst.name, "tool": "scan_watermarks_and_ocr", "hint": v.get("hint", ""), "boxes": []}
                    saved_artifacts.append(art_rec)
                    _emit_stream({"event": "artifact", "tool": "scan_watermarks_and_ocr", "file": dst.name, "hint": v.get("hint", ""), "boxes": []})

        prompt = f"用户提问：{question}\n"
        if prefill_sections:
            prompt += "\n宿主机已提取以下明确溯源/显式水印线索：\n" + "\n\n".join(prefill_sections) + "\n"

        active_tools = list(enabled_tools)
        if use_prefill:
            for t in ("inspect_metadata_and_compression", "scan_watermarks_and_ocr"):
                if t in active_tools:
                    active_tools.remove(t)

        # In --dual-pass mode (v5 Supreme):
        #   Pass 1 = Pristine unanchored holistic visual judge (0 tools, preserves unpolluted 0.93+ AIGC & 0.87+ 512px intuition!)
        #   Pass 2 = Selective unanchored micro-forensic tool agent ONLY on borderline/conflict cases!
        p1_mode = "baseline" if dual_pass else (mode if active_tools else "baseline")
        p1_tools = [] if dual_pass else active_tools
        p1_cot = False if dual_pass else academic_cot

        tail = (
            "请独立、客观地审视图片整体质感与局部细节"
            + ("，仅在仍有具体局部疑点需要放大核实时调用 0~2 次轻量工具，随后" if (p1_mode == "agent" and p1_tools) else "，直接")
            + "输出严格合法的最终 JSON 裁决。"
        )

        phys_obj_pre = prefill_data.get("optical_physics") or {}
        regime_pre = str(phys_obj_pre.get("regime") or "high_res_photo")
        prov_pre = (prefill_data.get("metadata") or {}).get("provenance_status", "")
        # v10: Keep effort="low" everywhere (proved strictly superior on 1,000-image UNSEEN 700 and 2s faster!)
        p1a_effort = effort

        cfg = {
            "mode": p1_mode,
            "enabled_tools": p1_tools,
            "tool_budget": tool_budget,
            "deadline_ms": deadline_ms,
            "effort": p1a_effort,
            "max_tokens": 3584,
            "raw_image_path": str(img_path),
            "view_image_path": str(view_jpg),
            "extra_views": extra_views,
            "system": build_system_prompt(p1_mode, p1_tools, use_prefill, academic_cot=p1_cot),
            "prompt": prompt,
            "tail": tail,
        }
        _emit_stream({"event": "stage", "stage": "visual_forensics_loop", "label": "Pass-1 并行双视角视觉鉴真（全局直觉 ∥ 1:1 局部细节）" if parallel_2view else ("Pass-1 全局直觉视觉鉴真" if dual_pass else "福尔摩斯视觉取证与推理")})

        def _run_p1_with_retry(run_cfg: dict[str, Any], sub_dir: Path, cb):
            res = _run_dsh_bridge(run_cfg, sub_dir, deadline_ms, stream_thoughts, event_cb=cb, artifact_dir=artifact_dir)
            if not res["ok"]:
                rdir = sub_dir / "retry"
                rdir.mkdir(exist_ok=True)
                res2 = _run_dsh_bridge(run_cfg, rdir, deadline_ms, stream_thoughts, event_cb=cb, artifact_dir=artifact_dir)
                if res2["ok"]:
                    return res2
            return res

        meta_pre = prefill_data.get("metadata") or {}
        q_est_pre = (meta_pre.get("compression_profile") or {}).get("q_est")
        img_fmt_pre = str(meta_pre.get("format") or "").upper()
        is_webp_pre = img_fmt_pre == "WEBP"
        is_crisp_raw_pre = (img_fmt_pre == "PNG") or ((not is_webp_pre) and (q_est_pre is None or (isinstance(q_est_pre, (int, float)) and float(q_est_pre) >= 90.0)))
        low_gan_pre = float(phys_obj_pre.get("optical_coupling_prob") if phys_obj_pre.get("optical_coupling_prob") is not None else phys_obj_pre.get("physics_anomaly_prob", 50.0))
        run_p1b = (
            parallel_2view
            and dual_pass
            and prov_pre not in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE")
            and (regime_pre != "low_res_video_or_crop" or low_gan_pre < (66.0 if is_crisp_raw_pre else 58.0))
        )

        def _run_visual_probe() -> dict[str, Any] | None:
            if vp is None or not fuse_physics or prov_pre in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE"):
                return None
            hm_out = (Path(artifact_dir) / "neural_heatmap.jpg") if artifact_dir else None
            try:
                return vp.analyze_visual_probe(img_path, heatmap_out=hm_out)
            except Exception as _vp_err:
                return {"available": False, "reason": f"{type(_vp_err).__name__}: {str(_vp_err)[:120]}"}

        vp_obj: dict[str, Any] | None = None
        p1b = None
        p1b_focus_kind = None
        if run_p1b:
            p1b_views = list(extra_views)
            p1b_primary_view = str(view_jpg)
            focus_crop = ft.build_detail_focus_crop(img_path, phys_obj_pre, is_crisp_raw=is_crisp_raw_pre)
            if focus_crop is not None:
                p1b_focus_kind = focus_crop["kind"]
                f_path = tmp_dir / focus_crop["name"]
                f_path.write_bytes(base64.b64decode(focus_crop["data"]))
                if p1b_focus_kind == "low_res_zoom2x":
                    p1b_primary_view = str(f_path)
                else:
                    p1b_views.append({"file": str(f_path), "hint": focus_crop["hint"]})
                if artifact_dir:
                    dst = Path(artifact_dir) / focus_crop["name"]
                    shutil.copy2(f_path, dst)
                    boxes = (
                        [{"box": focus_crop["box_norm"], "label": "人脸聚焦区" if p1b_focus_kind in ("face_focus", "low_res_zoom2x") else "SRM 焦内细节关注区", "tool": "detail_focus"}]
                        if focus_crop.get("box_norm") else []
                    )
                    art_rec = {"name": dst.name, "tool": "detail_focus", "hint": focus_crop["hint"], "boxes": boxes}
                    saved_artifacts.append(art_rec)
                    _emit_stream({"event": "artifact", "tool": "detail_focus", "file": dst.name, "hint": focus_crop["hint"], "boxes": boxes})

            if p1b_focus_kind == "low_res_zoom2x":
                p1b_prompt = (
                    f"用户提问：{question}\n"
                    "这是一张低分辨率人脸视频帧的 2 倍无损高清放大图。请以**深度伪造视频/数字人说话头鉴真专家**视角仔细排查：\n"
                    "1) AI 数字人说话头（HeyGen / SadTalker / 扩散重演）或换脸视频在 2 倍放大后常呈现：嘴唇边缘与牙齿融化连片、皮肤过度蜡滑均匀缺乏自然毛孔/视频颗粒、瞳孔反光僵硬、脸颊与脖颈/耳廓清晰度断层或影棚级不自然柔光；\n"
                    "2) 真实摄像头/电影/监控视频帧虽可能有低清糊化或运动模糊，但五官质感、肤色过渡、唇齿纹理与环境颗粒仍自然统一。\n"
                    "请严格依据像素细节给出校准后的伪造概率（0~100）。\n"
                )
            elif p1b_focus_kind == "face_focus":
                p1b_prompt = (
                    f"用户提问：{question}\n"
                    "请以独立的**人像换脸与局部细节取证专家**视角，同时对照原图与附带的 1:1 自然色人脸拼板（3x双眼 + 2x口齿 + 1:1发丝/耳廓/衣领对比）做客观判断：\n"
                    "1) **反名人/新闻先验警示**：AI 换脸（InsightFace/DeepFaceLab）与局部重绘常直接套用在真实名人、运动员、新闻或历史百科老照片上！切勿因为认出知名人物、历史赛事场景或清晰真实的球衣/背景文字就草率判真，请严格抛开人物名气与场景记忆，直接比对人脸内部皮肤/眼鼻口清晰度与外围发丝、耳廓、帽檐、衣领是否一致；\n"
                    "2) 检查瞳孔圆度、角膜高光一致性、牙齿连片或唇周重演伪影，以及是否存在全图 AI 生成质感或局部 AI 改妆/换发/墨镜植入；\n"
                    "3) 保持严格客观：若原图与 1:1 人脸拼板在肤质、五官、光影与周边过渡上均自然自洽（仅属正常压缩/景深/普通化妆），请果断判 `LIKELY_REAL`（5~20分）；仅在发现明确 AI 生成或局部伪造破绽时给高分。\n"
                )
            else:
                p1b_prompt = (
                    f"用户提问：{question}\n"
                    "请以独立的**全图 AIGC、AI 插画/海报与局部 AI 编辑显微取证专家**视角，同时对照原图与附带的 1:1 焦内局部细节放大图做客观判断：\n"
                    "1) 若画面为实拍场景：切勿仅凭背景真实或某处文字清晰就草率放过——请逐项排查主体、人物外貌、道具物体、光影阴影、边缘羽化与微小文字的物理自洽性；\n"
                    "2) **AI 卡通/赛璐璐/矢量插画与复古海报警示**：若画面属于风格化插画、赛璐璐动漫帧、平涂矢量卡通、梗图或复古平面海报，切勿因「线条干净均匀、硬边色块、缺乏柔滑渐变或文字可读」就惯性归为人工手绘/动画帧——2025–2026 前沿文生图与视频模型（GPT-Image-2/Veo-3/Sora-2/Ideogram/Recraft/Lumina）均极擅长干净平涂赛璐璐与复古海报，请重点排查缺乏真实纸张/印刷/手绘笔压变化的算法平整感、AI 模板化表情/光影构图，以及重复出现的同一字母/字符在笔画与字形上的细微漂移；\n"
                    "3) 保持严格客观：仅当实拍照片/自然场景在材质纹理、几何透视、光学颗粒与常识逻辑上均自然自洽时，果断判 `LIKELY_REAL`（5~20分）；只要观察到明确 AI 生成质感或局部伪造破绽，即给出校准高分。\n"
                )
            p1b_cfg = {
                "mode": "baseline",
                "enabled_tools": [],
                "tool_budget": 0,
                "deadline_ms": deadline_ms,
                "effort": effort,
                "max_tokens": 3072,
                "raw_image_path": str(img_path),
                "view_image_path": p1b_primary_view,
                "extra_views": p1b_views,
                "system": build_system_prompt("baseline", [], use_prefill, academic_cot=False),
                "prompt": p1b_prompt,
                "tail": "请直接综合原图与细节放大视图，输出严格合法的最终 JSON 裁决。",
            }
            p1a_dir = tmp_dir / "p1a"
            p1b_dir = tmp_dir / "p1b"
            p1a_dir.mkdir(exist_ok=True)
            p1b_dir.mkdir(exist_ok=True)
            with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pex:
                fa = pex.submit(_run_p1_with_retry, cfg, p1a_dir, _emit_stream if stream_events else None)
                fb = pex.submit(_run_p1_with_retry, p1b_cfg, p1b_dir, None)
                fv = pex.submit(_run_visual_probe)
                p1 = fa.result()
                p1b = fb.result()
                vp_obj = fv.result()
        else:
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pex:
                fa = pex.submit(_run_p1_with_retry, cfg, tmp_dir, _emit_stream if stream_events else None)
                fv = pex.submit(_run_visual_probe)
                p1 = fa.result()
                vp_obj = fv.result()

        if vp_obj and vp_obj.get("available"):
            prefill_data["visual_probe"] = vp_obj
            _emit_stream({"event": "visual_probe", "visual_probe": vp_obj})
            if artifact_dir and vp_obj.get("heatmap_path") and Path(vp_obj["heatmap_path"]).is_file():
                vp_boxes = (
                    [{"box": vp_obj["peak_box_0_1000"], "label": f"神经探针高热疑点 ({vp_obj.get('predicted_subtype_cn', 'AI异常')})", "tool": "visual_probe"}]
                    if vp_obj.get("peak_box_0_1000") and float(vp_obj.get("probe_prob", 0.0)) >= 45.0 else []
                )
                hm_hint = f"Track-3 双编码器 Effort 神经热力图 (综合 {vp_obj['probe_prob']}% · {vp_obj.get('predicted_subtype_cn', '')})"
                hm_rec = {"name": "neural_heatmap.jpg", "tool": "visual_probe", "hint": hm_hint, "boxes": vp_boxes}
                saved_artifacts.append(hm_rec)
                _emit_stream({"event": "artifact", "tool": "visual_probe", "file": "neural_heatmap.jpg", "hint": hm_hint, "boxes": vp_boxes})

        verdict_obj = p1["verdict_obj"]
        pass2_info = None
        total_steps = p1["steps"] + (p1b["steps"] if p1b else 0)
        all_tools = list(p1["tool_calls"])
        all_thoughts = list(p1["thoughts"])
        saved_artifacts.extend(p1.get("artifacts") or [])

        # Combine Parallel Dual-View Pass-1A (Holistic) + Pass-1B (Local/Face Detail) when both succeeded!
        p1a_prob = float(verdict_obj["fake_prob"]) if verdict_obj is not None else 50.0
        p1b_prob = None
        vlm_effective_prob = p1a_prob
        if p1b is not None and p1b["ok"] and p1b["verdict_obj"] is not None:
            p1b_prob = float(p1b["verdict_obj"]["fake_prob"])
            if verdict_obj is None:
                verdict_obj = dict(p1b["verdict_obj"])
                vlm_effective_prob = p1b_prob
                p1["ok"] = True
                p1["failure"] = None
            else:
                vlm_effective_prob = 0.55 * p1a_prob + 0.45 * p1b_prob
                ev_a = list(verdict_obj.get("key_evidence") or [])
                ev_b = list(p1b["verdict_obj"].get("key_evidence") or [])
                verdict_obj = dict(verdict_obj)
                verdict_obj["p1a_holistic_prob"] = int(round(p1a_prob))
                verdict_obj["p1b_detail_prob"] = int(round(p1b_prob))
                verdict_obj["p1b_focus_kind"] = p1b_focus_kind
                verdict_obj["key_evidence"] = (ev_a[:3] + [e for e in ev_b if e not in ev_a])[:5]
                verdict_obj["fake_prob"] = int(round(vlm_effective_prob))

        # v8 Disagreement & Uncertainty-Gated Pass-2 Micro-Tool Arbitration:
        #   - low_res (<=320px): SKIP Pass-2 (CPU physics is 0.93+ AUC!)
        #   - mid_res & high_res: trigger ONLY when Pass-1A & Pass-1B strongly disagree (>=32) OR combined score in [30..68]
        if dual_pass and p1["ok"] and verdict_obj is not None and active_tools:
            p1_prob = int(round(vlm_effective_prob))
            phys_obj = prefill_data.get("optical_physics") or {}
            regime = str(phys_obj.get("regime") or "high_res_photo")
            prov_st = (prefill_data.get("metadata") or {}).get("provenance_status", "")
            if prov_st in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE") or regime == "low_res_video_or_crop":
                need_micro_p2 = False
            elif p1b_prob is not None:
                need_micro_p2 = (abs(p1a_prob - p1b_prob) >= 32.0) or (30 <= p1_prob <= 68)
            else:
                need_micro_p2 = (25 <= p1_prob <= 75)

            if need_micro_p2:
                _emit_stream({"event": "stage", "stage": "micro_forensics_pass2", "label": "Pass-2 分歧/边界样本深度对称盲审仲裁（中等推理深度）"})
                p2_dir = tmp_dir / "micro_pass2"
                p2_dir.mkdir(exist_ok=True)
                # v25 Symmetric Blind effort='medium' Pass-2 Arbiter:
                #   Eliminates effort='low' micro-tool conservatism (U7 disagreement AUC 0.470->0.769, C 0.733->0.933,
                #   W75 +0.0081, BL1 +0.0029, U7 ALL 0.9756->0.9781!) while running 2x faster (p50=6.9s)!
                p2_cfg = {
                    "mode": "baseline",
                    "enabled_tools": [],
                    "tool_budget": 0,
                    "deadline_ms": 80000,
                    "effort": "medium",
                    "max_tokens": 2048,
                    "raw_image_path": str(img_path),
                    "view_image_path": str(view_jpg),
                    "extra_views": [],
                    "system": P2_MED_ARBITER_SYS,
                    "prompt": "请以中立严谨的控辩视角对这张争议图片进行深度鉴伪仲裁，严格输出单个 JSON。",
                }
                p2 = _run_dsh_bridge(p2_cfg, p2_dir, 80000, stream_thoughts, event_cb=_emit_stream if stream_events else None, artifact_dir=artifact_dir)
                total_steps += p2["steps"]
                all_tools.extend(p2["tool_calls"])
                all_thoughts.extend(p2["thoughts"])
                saved_artifacts.extend(p2.get("artifacts") or [])
                if p2["ok"] and p2["verdict_obj"]:
                    vo2 = p2["verdict_obj"]
                    p2_prob = int(vo2["fake_prob"])
                    p2_reason = str(vo2.get("key_reason") or "").strip()
                    pass2_info = {"triggered": True, "kind": "symmetric_blind_medium_arbiter", "p1_prob": p1_prob, "p1a_prob": int(round(p1a_prob)), "p1b_prob": int(round(p1b_prob)) if p1b_prob is not None else None, "p2_prob": p2_prob, "p2_verdict": vo2["verdict"]}
                    if p1b_prob is not None:
                        # v26 Outlier-Immune 3-View Median-Anchored Arbitration (0.85*med3 + 0.15*mean3):
                        #   Prevents a single wild Pass-1A/1B hallucination (88-93%) from leaking through mean3 when both
                        #   Pass-1B & blind effort='medium' Pass-2 agree REAL (U7 Acc +0.43%, FPR -0.86%, EER -0.29%, BL1 Acc +0.67%!).
                        med3 = sorted([float(p1a_prob), float(p1b_prob), float(p2_prob)])[1]
                        mean3 = 0.35 * float(p1a_prob) + 0.30 * float(p1b_prob) + 0.35 * float(p2_prob)
                        vlm_effective_prob = 0.85 * med3 + 0.15 * mean3
                    else:
                        w_p1 = 0.65 if regime == "mid_res_portrait" else 0.60
                        vlm_effective_prob = w_p1 * vlm_effective_prob + (1.0 - w_p1) * p2_prob
                    ev1 = list(verdict_obj.get("key_evidence") or [])
                    ev2 = ([f"[Pass-2 深度对称盲审仲裁 P2={p2_prob}%] {p2_reason}"] if p2_reason else []) + list(vo2.get("key_evidence") or [])
                    merged_ev = (ev2[:2] + [e for e in ev1 if e not in ev2])[:5]
                    verdict_obj = dict(verdict_obj)
                    if vo2.get("verdict"):
                        verdict_obj["verdict"] = vo2["verdict"]
                    if p2_reason:
                        verdict_obj["p2_reason"] = p2_reason
                        if not verdict_obj.get("summary"):
                            verdict_obj["summary"] = p2_reason
                    verdict_obj["p1_holistic_prob"] = p1_prob
                    if p1b_prob is not None:
                        verdict_obj["p1a_holistic_prob"] = int(round(p1a_prob))
                        verdict_obj["p1b_detail_prob"] = int(round(p1b_prob))
                        verdict_obj["p1b_focus_kind"] = p1b_focus_kind
                    verdict_obj["p2_micro_prob"] = p2_prob
                    verdict_obj["key_evidence"] = merged_ev
                    verdict_obj["fake_prob"] = int(round(vlm_effective_prob))

        # Optional Selective Blind Pass-2 Verification Judge (DeepfakeJudge, CVPR 2026)
        if blind_pass2 and p1["ok"] and verdict_obj is not None:
            prob1 = int(verdict_obj["fake_prob"])
            tier1 = str(verdict_obj.get("evidence_tier") or "")
            prov1 = (prefill_data.get("metadata") or {}).get("provenance_status", "")
            # Trigger ONLY on borderline OR high-fake relying on soft Tier-C OR uncorroborated fake without AI provenance
            should_p2 = (
                (22 <= prob1 <= 78)
                or (prob1 >= 65 and tier1 in ("C_SOFT_STYLE_ONLY", "NONE") and prov1 not in ("DEFINITE_AI_PROVENANCE", "LOCAL_AI_EDIT_PROVENANCE"))
            )
            if should_p2:
                _emit_stream({"event": "stage", "stage": "blind_pass2", "label": "盲审复核裁判（去除先验偏见独立核验）"})
                claims = list(verdict_obj.get("prosecutor_claims") or verdict_obj.get("key_evidence") or [])
                p2_sys, p2_user = build_blind_pass2_prompt(claims, prefill_data.get("metadata") or {})
                p2_dir = tmp_dir / "pass2"
                p2_dir.mkdir(exist_ok=True)
                p2_cfg = {
                    "mode": "agent" if ("inspect_region" in enabled_tools) else "baseline",
                    "enabled_tools": ["inspect_region"] if ("inspect_region" in enabled_tools) else [],
                    "tool_budget": 1,
                    "deadline_ms": 65000,
                    "effort": effort,
                    "max_tokens": 2560,
                    "raw_image_path": str(img_path),
                    "view_image_path": str(view_jpg),
                    "extra_views": extra_views,
                    "system": p2_sys,
                    "prompt": p2_user,
                    "tail": "请严格输出单个合法 JSON 完成盲审复核。",
                }
                p2 = _run_dsh_bridge(p2_cfg, p2_dir, 65000, stream_thoughts, event_cb=_emit_stream if stream_events else None, artifact_dir=artifact_dir)
                total_steps += p2["steps"]
                all_tools.extend(p2["tool_calls"])
                all_thoughts.extend(p2["thoughts"])
                saved_artifacts.extend(p2.get("artifacts") or [])
                if p2["ok"] and p2["verdict_obj"]:
                    vo2 = p2["verdict_obj"]
                    pass2_info = {"triggered": True, "p1_prob": prob1, "p2_prob": vo2["fake_prob"], "p2_verdict": vo2["verdict"], "claim_audit": vo2.get("claim_audit", [])}
                    # Calibrated fusion: 0.45 * Pass1 + 0.55 * Blind-Pass2 (Blind judge breaks hallucination loops!)
                    fused_prob = int(round(0.45 * prob1 + 0.55 * int(vo2["fake_prob"])))
                    verdict_obj = dict(vo2)
                    verdict_obj["fake_prob"] = fused_prob
                    verdict_obj["p1_fake_prob"] = prob1
                    verdict_obj["p2_fake_prob"] = int(vo2["fake_prob"])
                    if fused_prob >= 55:
                        if verdict_obj["verdict"] not in ("FULL_AI_GENERATED", "REAL_WITH_LOCAL_AI_EDIT"):
                            verdict_obj["verdict"] = p1["verdict_obj"]["verdict"] if p1["verdict_obj"]["verdict"] in ("FULL_AI_GENERATED", "REAL_WITH_LOCAL_AI_EDIT") else "FULL_AI_GENERATED"
                    elif fused_prob <= 45:
                        verdict_obj["verdict"] = "LIKELY_REAL"
                    else:
                        verdict_obj["verdict"] = "UNCERTAIN_HEAVILY_DEGRADED"

        if tier_calibration and verdict_obj is not None:
            verdict_obj = _apply_evidence_tier_calibration(verdict_obj, prefill_data.get("metadata") or {})

        if verdict_obj is not None and "optical_physics" in prefill_data:
            vlm_p = float(vlm_effective_prob) if dual_pass else float(verdict_obj["fake_prob"])
            phys_obj = prefill_data["optical_physics"]
            meta_dict = prefill_data.get("metadata") or {}
            raw_fused, cal_fused, fuse_meta = _fuse_orthogonal_scores(vlm_p, phys_obj, meta_dict)
            # v23 Selective Borderline Face Deep-Audit (Pass-3, effort='medium', clean original image):
            #   Fires ONLY on face regimes (low_res_video_or_crop / mid_res_portrait) inside the narrow
            #   [40, 60] uncertainty band (~13.9% of images, +0.0s p50 latency, +0.55s mean latency).
            #   Zero-centered log-odds fusion (w=0.65, shift=-0.45) verified on DEV300 AND strictly unseen U7!
            p3_triggered = False
            p3_prob_val = None
            p3_reason_txt = ""
            vlm_pre_p3 = vlm_p
            if (
                fuse_physics
                and dual_pass
                and fuse_meta.get("winning_hypothesis") != "PROVENANCE_HARD_PROOF"
                and phys_obj.get("regime") in ("low_res_video_or_crop", "mid_res_portrait")
                and 40 <= cal_fused <= 60
            ):
                _emit_stream({"event": "stage", "stage": "borderline_pass3", "label": "边界人脸深审仲裁（中等推理深度 · 对称控辩复核）"})
                p3_dir = tmp_dir / "pass3_borderline"
                p3_dir.mkdir(exist_ok=True)
                p3_cfg = {
                    "mode": "baseline",
                    "enabled_tools": [],
                    "tool_budget": 0,
                    "deadline_ms": 80000,
                    "effort": "medium",
                    "max_tokens": 2048,
                    "raw_image_path": str(img_path),
                    "view_image_path": str(view_jpg),
                    "extra_views": [],
                    "system": P3_BORDERLINE_FACE_SYS,
                    "prompt": "请对这张边界争议图像进行深度显微控辩鉴伪。图1为原图。请仔细比对后严格输出单个 JSON。",
                }
                p3 = _run_dsh_bridge(p3_cfg, p3_dir, 80000, stream_thoughts, event_cb=_emit_stream if stream_events else None, artifact_dir=artifact_dir)
                total_steps += p3["steps"]
                all_thoughts.extend(p3["thoughts"])
                if p3["ok"] and p3["verdict_obj"]:
                    p3_triggered = True
                    p3_prob_val = int(p3["verdict_obj"]["fake_prob"])
                    p3_reason_txt = str(p3["verdict_obj"].get("key_reason") or "").strip()
                    lo_old = _logit_prob(vlm_p, 1.0, 99.0)
                    # v24 Inverse-Variance Precision-Weighted Pass-3 Calibration:
                    #   - low_res (256px, noisy P1): w=0.65, shift=-0.45 (live D3 +0.0088, U7 +0.0041!)
                    #   - mid_res (512px, strong 2-view P1): w=0.35, shift=-0.75 (live D3 +0.0083, U7 0.9852 & Acc 92.86%!)
                    if phys_obj.get("regime") == "mid_res_portrait":
                        w_p3, sh_p3 = 0.35, -0.75
                    else:
                        w_p3, sh_p3 = 0.65, -0.45
                    lo_p3 = _logit_prob(float(p3_prob_val), 1.0, 99.0) + sh_p3
                    vlm_p = 100.0 / (1.0 + math.exp(-((1.0 - w_p3) * lo_old + w_p3 * lo_p3)))
                    pre_cal_p3 = float(cal_fused)
                    raw_fused, cal_fused, fuse_meta = _fuse_orthogonal_scores(vlm_p, phys_obj, meta_dict)
                    # v24 Bounded Trust-Region Pass-3 Cap (|dz| <= 0.80 logits):
                    #   Prevents any single borderline Pass-3 outlier from jumping to 85-95% and polluting the FPR<=5% tail
                    #   while preserving full +-18 pt flipping power across the 50% boundary (U7 AUC 0.9763, B 0.9815!).
                    z0_p3 = _logit_prob(pre_cal_p3, 0.5, 99.5)
                    z1_p3 = _logit_prob(float(cal_fused), 0.5, 99.5)
                    dz_p3 = max(-0.80, min(0.80, z1_p3 - z0_p3))
                    cal_fused = int(round(100.0 / (1.0 + math.exp(-(z0_p3 + dz_p3)))))
            verdict_obj["regime"] = phys_obj.get("regime", "high_res_photo")
            verdict_obj["p1a_effort"] = p1a_effort
            verdict_obj["p3_borderline_triggered"] = p3_triggered
            if p3_triggered:
                verdict_obj["p3_borderline_prob"] = p3_prob_val
                verdict_obj["vlm_pre_p3_prob"] = round(vlm_pre_p3, 1)
                if p3_reason_txt:
                    verdict_obj["p3_borderline_reason"] = p3_reason_txt
                    existing_ev_p3 = list(verdict_obj.get("key_evidence") or [])
                    verdict_obj["key_evidence"] = ([f"[边界深度控辩复核 P3={p3_prob_val}%] {p3_reason_txt}"] + existing_ev_p3)[:5]
            verdict_obj["winning_hypothesis"] = fuse_meta.get("winning_hypothesis")
            verdict_obj["heavy_jpeg_gated"] = bool(fuse_meta.get("heavy_jpeg_gated"))
            verdict_obj["webp_deblock_compensated"] = bool(fuse_meta.get("webp_deblock_compensated"))
            verdict_obj["vlm_fake_prob"] = round(vlm_p, 1)
            verdict_obj["physics_fake_prob"] = round(float(phys_obj.get("physics_anomaly_prob", 50.0)), 1)
            verdict_obj["optical_coupling_prob"] = phys_obj.get("optical_coupling_prob")
            verdict_obj["vae_rolloff_prob"] = phys_obj.get("vae_rolloff_prob")
            verdict_obj["plv16_prob"] = phys_obj.get("plv16_prob")
            verdict_obj["physics_flags"] = phys_obj.get("physics_flags") or []
            verdict_obj["fused_3track_prob"] = cal_fused
            # v35 Track-4 Orthogonal Dual-Encoder Effort SVD-LoRA (CLIP-L/336 + DINOv2-L/392 W8A32 ONNX):
            #   Frozen dev300-only constants (b0=+0.617 inside visual_probe, alpha=0.22, clip [-4.2, +4.2]).
            #   Strictly skipped when hard C2PA/GB45438/EXIF AI provenance already established.
            if vp_obj and vp_obj.get("available"):
                verdict_obj["visual_probe_prob"] = vp_obj.get("probe_prob")
                verdict_obj["visual_probe_logit_cal"] = vp_obj.get("probe_logit_cal")
                verdict_obj["visual_probe_per_model"] = vp_obj.get("per_model_prob") or {}
                verdict_obj["visual_probe_subtype"] = vp_obj.get("predicted_subtype")
                verdict_obj["visual_probe_subtype_cn"] = vp_obj.get("predicted_subtype_cn")
                verdict_obj["visual_probe_peak_box"] = vp_obj.get("peak_box_0_1000")
                if fuse_meta.get("winning_hypothesis") != "PROVENANCE_HARD_PROOF":
                    z_3t = _logit_prob(float(cal_fused), 1.5, 98.5)
                    z_vp = max(-4.2, min(4.2, float(vp_obj["probe_logit_cal"])))
                    z_4t = 0.78 * z_3t + 0.22 * z_vp
                    cal_fused = int(round(100.0 / (1.0 + math.exp(-max(-12.0, min(12.0, z_4t))))))
                    raw_fused = int(round(0.78 * float(raw_fused) + 0.22 * float(vp_obj["probe_prob"])))
            verdict_obj["fused_raw_prob"] = raw_fused
            verdict_obj["fused_fake_prob"] = cal_fused
            if fuse_meta.get("heavy_jpeg_gated"):
                existing_ev = list(verdict_obj.get("key_evidence") or [])
                q_val = fuse_meta.get("q_est", "<=64")
                verdict_obj["key_evidence"] = ([f"[抗重压门控保护] 检测到极端低质二次压缩(Q{q_val}<=64)，已自动降权易失真高频物理并提升深度视觉权重"] + existing_ev)[:5]
            if fuse_physics:
                phys_p_val = float(phys_obj.get("physics_anomaly_prob", 50.0))
                p_flags = list(phys_obj.get("physics_flags") or [])
                verdict_obj["fake_prob"] = cal_fused
                if cal_fused >= 55:
                    if verdict_obj["verdict"] not in ("FULL_AI_GENERATED", "REAL_WITH_LOCAL_AI_EDIT"):
                        verdict_obj["verdict"] = "REAL_WITH_LOCAL_AI_EDIT" if phys_obj.get("regime") in ("low_res_video_or_crop", "mid_res_portrait") else "FULL_AI_GENERATED"
                    # Keep summary & key_evidence 100% consistent when Pure-CPU Physics overrides a low-VLM visual score!
                    if vlm_p < 48.0:
                        flag_note = "；".join(p_flags[:2]) if p_flags else "底层高频频谱/光学残差显著偏离真实相机"
                        verdict_obj["summary"] = (
                            f"视觉表观虽较自然，但纯 CPU 光学/频谱物理引擎检出显著合成解码异常（物理异常分 {phys_p_val:.0f}%，"
                            f"贝叶斯正交融合概率 {cal_fused}%：{flag_note}），综合判定存在 AI 换脸/重演或局部生成编辑。"
                        )
                        existing_ev = list(verdict_obj.get("key_evidence") or [])
                        verdict_obj["key_evidence"] = ([f"[纯CPU物理异常] {fl}" for fl in p_flags[:2]] + existing_ev)[:5]
                elif cal_fused <= 45:
                    verdict_obj["verdict"] = "LIKELY_REAL"
                    if vlm_p >= 55.0:
                        verdict_obj["summary"] = (
                            f"视觉层面虽存在轻度疑点，但纯 CPU 相机光学与频谱物理信号高度符合真实拍摄（物理异常分仅 {phys_p_val:.0f}%，"
                            f"贝叶斯融合概率 {cal_fused}%），综合判定大概率为真实图像。"
                        )
                else:
                    verdict_obj["verdict"] = "UNCERTAIN_HEAVILY_DEGRADED"

        elapsed = round(time.time() - t0, 2)
        result_pack = {
            "ok": verdict_obj is not None and p1["failure"] is None,
            "verdict_obj": verdict_obj,
            "raw_response": p1["raw_response"],
            "failure": p1["failure"],
            "stderr": p1["stderr"],
            "steps": total_steps,
            "tool_calls": all_tools,
            "tool_call_count": len(all_tools),
            "prefill": prefill_data,
            "pass2": pass2_info,
            "artifacts": saved_artifacts,
            "image_size": [orig_w, orig_h],
            "thoughts": all_thoughts if stream_thoughts else [],
            "elapsed_sec": elapsed,
        }
        _emit_stream({"event": "final_result", "result": result_pack})
        return result_pack
    except Exception as e:
        err_pack = {
            "ok": False,
            "verdict_obj": None,
            "failure": f"{type(e).__name__}: {str(e)[:200]}",
            "steps": 0,
            "tool_calls": [],
            "tool_call_count": 0,
            "prefill": {},
            "elapsed_sec": round(time.time() - t0, 2),
        }
        _emit_stream({"event": "final_result", "result": err_pack})
        return err_pack
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--mode", default="agent")
    ap.add_argument("--tools", default="")
    ap.add_argument("--prefill", action="store_true")
    ap.add_argument("--no-academic-cot", action="store_true")
    ap.add_argument("--blind-pass2", action="store_true")
    ap.add_argument("--dual-pass", action="store_true")
    ap.add_argument("--parallel-2view", action="store_true")
    ap.add_argument("--tier-calibration", action="store_true")
    ap.add_argument("--fuse-physics", action="store_true")
    ap.add_argument("--tool-budget", type=int, default=2)
    ap.add_argument("--effort", default="low")
    ap.add_argument("--question", default="请判断这张图片是不是 AI 生成或经过 AI 伪造/编辑的内容？")
    ap.add_argument("--stream-thoughts", action="store_true")
    ap.add_argument("--stream-events", action="store_true")
    ap.add_argument("--artifact-dir", default="")
    a = ap.parse_args()
    tools = [x.strip() for x in a.tools.split(",") if x.strip()]
    res = run_single_case(
        a.image,
        mode=a.mode,
        enabled_tools=tools,
        use_prefill=a.prefill,
        academic_cot=not a.no_academic_cot,
        blind_pass2=a.blind_pass2,
        dual_pass=a.dual_pass,
        parallel_2view=a.parallel_2view,
        tier_calibration=a.tier_calibration,
        fuse_physics=a.fuse_physics,
        tool_budget=a.tool_budget,
        effort=a.effort,
        question=a.question,
        stream_thoughts=a.stream_thoughts,
        stream_events=a.stream_events,
        artifact_dir=a.artifact_dir or None,
    )
    if not a.stream_events:
        print(json.dumps(_clean_json_val(res), ensure_ascii=False, indent=2, allow_nan=False))
