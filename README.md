<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://capsule-render.vercel.app/api?type=waving&color=0:0d111a,50:1c2541,100:c6841c&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=f5d084&fontAlignY=40&desc=Explainable%20AI%20Image%20%26%20Deepfake%20Forensics%20Agent&descSize=16&descColor=e2e8f0&descAlignY=66" />
  <source media="(prefers-color-scheme: light)" srcset="https://capsule-render.vercel.app/api?type=waving&color=0:182032,55:2c3b5e,100:d59b2d&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=fff6dc&fontAlignY=40&desc=Explainable%20AI%20Image%20%26%20Deepfake%20Forensics%20Agent&descSize=16&descColor=f1f5f9&descAlignY=66" />
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d111a,50:1c2541,100:c6841c&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=f5d084&fontAlignY=40&desc=Explainable%20AI%20Image%20%26%20Deepfake%20Forensics%20Agent&descSize=16&descColor=e2e8f0&descAlignY=66" width="100%" alt="Holmes 221B" />
</picture>

<p>
  <b>English</b> &nbsp;|&nbsp; <a href="README_CN.md">简体中文</a>
</p>

<p>
  <a href="#motivation">Motivation</a> &nbsp;·&nbsp;
  <a href="#highlights">Highlights</a> &nbsp;·&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
  <a href="#benchmarks">Benchmarks</a> &nbsp;·&nbsp;
  <a href="#quickstart">Quickstart</a> &nbsp;·&nbsp;
  <a href="#contributors">Contributors</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Hackbridge%20%C3%97%20neXus-2027-c6841c?style=flat-square" alt="Hackbridge x neXus 2027" />
  <img src="https://img.shields.io/badge/Blind%20Test%20AUC-0.9894-10b981?style=flat-square" alt="Blind Test AUC 0.9894" />
  <img src="https://img.shields.io/badge/Local%20Edit%20AUC-1.0000-a78bfa?style=flat-square" alt="Local Edit AUC 1.0000" />
  <img src="https://img.shields.io/badge/Pure--CPU%20Runtime-Zero%20GPU-0ea5e9?style=flat-square" alt="Pure-CPU Runtime" />
  <img src="https://img.shields.io/badge/Private%20Models-Zero-f43f5e?style=flat-square" alt="Zero Private Models" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python 3.11+" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=flat-square" alt="MIT License" /></a>
</p>

</div>

<div align="center">
<table>
  <tr>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-idle.png" width="108" alt="Idle" /><br/><sub><b>IDLE</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-thinking.png" width="108" alt="Thinking" /><br/><sub><b>THINKING</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-tool.png" width="108" alt="Tool" /><br/><sub><b>TOOL</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-fake.png" width="108" alt="Fake" /><br/><sub><b>FAKE</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-real.png" width="108" alt="Real" /><br/><sub><b>REAL</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-uncertain.png" width="108" alt="Uncertain" /><br/><sub><b>UNCERTAIN</b></sub></td>
  </tr>
</table>
<sub>6-state detective mascot inside the standalone Baker Street 221B Web UI, transitioning live with reasoning, pixel forensics, and verdicts.</sub>
</div>

---

## Motivation

Real-world AI image and deepfake detection fails across three orthogonal axes:

- **General VLMs miss sub-pixel and low-resolution signals.** Multimodal LLMs understand global semantics, yet collapse on 256px video face-swaps, talking-head reenactments, and seamless instruction-based local edits—scoring only **`0.7447`–`0.7889` ROC-AUC** once metadata is stripped.
- **Public supervised detectors break under social-media degradation.** Even strong open-source detectors trained on millions of images drop sharply under real distribution shifts: on our 4-stratum social-stripped blind test, `CommunityForensics-ViT` (CVPR'25) drops from `0.8043` raw to **`0.7459`** stripped and **`0.6660`** under `0.6×` downscaling, while popular Hugging Face classifiers fall to `0.52`–`0.69`.
- **Opaque probability scores are unusable in high-stakes verification.** A single number without localized evidence, pixel crops, or counter-arguments cannot distinguish an authentic studio portrait from a subtle local edit.

**Core Design:** Holmes fuses **four strictly orthogonal signal tracks**—without ever feeding numerical detector scores into the VLM prompt (eliminating anchoring bias)—combining a general OpenAI-compatible VLM, training-free codec-orthogonal classical optics/Fourier physics, and an open-source anti-degradation **ICML'25 Effort SVD-LoRA** dual-encoder visual probe exported to lossless pure-CPU `W8A32` ONNX.

---

## Highlights

- **4-Track Orthogonal Forensics (Zero Private Models, Zero GPU at Runtime):**
  - **Track 1 · Parallel 2-View MLLM Reasoning:** Runs holistic inspection and 1:1 natural-color detail crops (`ForensicZoom` / `2×` Lanczos / in-focus patch) in parallel, escalating disagreements to a tool-free symmetric blind arbiter (`0.85·median + 0.15·mean`) and borderline faces to a trust-region deep audit (`|Δz| ≤ 0.80`).
  - **Track 2 · ~120 ms Training-Free Pure-CPU Physics:** Combines **7-view 2D Dihedral Antisymmetric Odd-8 (`M − M_EE`)** (algebraically annihilating both JPEG `8×8` DCT-II and WebP VP8 `4×4` deblocking), **Rayleigh-exact `PLV-16`**, scale-invariant **`H4` odd-16 comb peaks**, multi-scale Bayer CFA green-excess, and a 228 KB **YuNet Face X-Ray** seam detector.
  - **Track 3 · Open-Source Dual-Encoder Effort SVD-LoRA Pure-CPU ONNX (`Holmes-VisualProbe`):** Freezes principal pretrained singular directions of `CLIP-ViT-L/14@336` + `DINOv2-ViT-L/14@392` and trains only rank-32 orthogonal residual subspaces (`r=32`) under online adversarial multi-degradation (`RAW` / `JPEG Q45–92` / `WebP` / `Blur` / `Scale`). Exported via lossless `MatMulNBits W8A32` ONNX (`r ≥ 0.9996` vs FP32), executed concurrently with Track 1 for **0.0 s added wall-clock latency**, and emits a **pixel-aligned Inferno anomaly heatmap** + peak bounding box. Compact **`39 MB`** FP16 adapters ship directly in `weights/`.
  - **Track 4 · Bayesian Log-Odds MAP Fusion:** Combines all tracks with zero-leakage calibrated log-odds and automatic codec/degradation guards (`Q ≤ 64`, `WebP VP8`, Gaussian blur, and downscaling).
- **State-of-the-Art Generalization & Degradation Robustness:** Achieves **`0.9893` / `0.9894` ROC-AUC** (`94.5%` / `94.8%` Acc, `5.0%`–`5.5%` EER, **`1.0000` Local Edit AUC**) on the 400-image sealed blind test and stays **`0.9528`–`0.9847` ROC-AUC** across heavy `JPEG Q55`, `WebP Q75`, `Blur σ=1.0`, and `0.6×` downscaling—outperforming `CommunityForensics-ViT` (CVPR'25) by **`+24.3%`–`+30.0%` AUC**.
- **Explainable Baker Street 221B Web Workstation:** Native `@deepseek-ai/dsh@0.2.2-alpha.3` web workbench featuring Obsidian Dark / Parchment Light themes, live 6-state detective mascot, interactive Before/After **Neural Forgery Heatmap & 1:1 Crop Slider Lightbox**, right-sidebar Caseboard, 6 one-click zero-metadata demo cases, and printable HTML/PDF forensic dossiers.

---

## Architecture

```mermaid
flowchart LR
    IMG(["Input Image<br/>Raw / Stripped / Q55 / WebP / Blur / 0.6x"]) --> T0["Turn-0 Provenance + Q_est + OCR<br/>(C2PA / GB 45438-2025 / Watermarks)"]

    subgraph T1 ["Track-1: Parallel 2-View MLLM"]
        P1["Pass-1A Holistic || Pass-1B 1:1 Detail<br/>(2x Lanczos / ForensicZoom / In-Focus Crop)"]
        P2["Pass-2 Blind Arbiter + Pass-3 Face Audit"]
        P1 --> P2
    end

    subgraph T2 ["Track-2: ~120ms Pure-CPU Physics"]
        PH["2D Dihedral M-M_EE Odd-8 + PLV-16 + H4 Comb<br/>Bayer CFA Veto + YuNet Face X-Ray + nyq_md"]
    end

    subgraph T3 ["Track-3: Effort W8A32 Pure-CPU ONNX (Parallel)"]
        VP["0.65 CLIP-L/336 + 0.35 DINOv2-L/392<br/>Effort SVD-LoRA -> Score + Subtype + Heatmap"]
    end

    subgraph T4 ["Track-4: Orthogonal Bayesian MAP Fusion"]
        MAP["4-Hyp Log-Odds MAP + Anti-Degradation Shields<br/>z_final = 0.78 * z_3track + 0.22 * z_probe"]
    end

    T0 --> P1
    T0 --> PH
    T0 --> VP
    P2 --> MAP
    PH --> MAP
    VP --> MAP
    MAP --> OUT(["Verdict + 4-Track Telemetry + Heatmap + 1:1 Crops + Dossier"])
```

---

## Benchmarks

Evaluated end-to-end on our 1,400-image 1:1 resolution-matched 4-stratum benchmark spanning **30 generators & authentic sources** (`DF40`, `DeepFakeFace`, `OpenFake` 2025–2026 T2I, `FLUX.2`/`Qwen-Image-Edit` local edits). All `stripped` splits undergo full metadata wiping + max-edge `1440px` + JPEG `Q78` recompression. Every `acad_test400` result is a strict **one-shot sealed blind evaluation** (zero overlap, zero tuning). Full per-stratum metrics are in **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**.

### 1. Head-to-Head Comparison vs. Public Open-Source Detectors (Threshold-Free `ROC-AUC` ↑)

| Model / System | Architecture / Source | Sealed Blind `test400` (`str`) | Sealed Blind `test400` (`raw`) | Primary `dev1000` (`str`) | Stress `JPEG Q55` | Stress `WebP Q75` | Stress `Blur σ=1.0` | Stress `Scale 0.6×` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `dima806-Deepfake-ViT` | ViT-B/16 (`dima806/deepfake_vs_real...`) | 0.4587 | 0.4638 | 0.4188 | 0.4042 | 0.4060 | 0.4196 | 0.4214 |
| `Organika-SDXL-Swin` | Swin-Base (`Organika/sdxl-detector`) | 0.5285 | 0.5945 | 0.5183 | 0.4974 | 0.5426 | 0.5262 | 0.5469 |
| `umm-maybe-AI` | Swin-Base (`umm-maybe/AI-image-detector`) | 0.5832 | 0.5618 | 0.6040 | 0.5750 | 0.5739 | 0.5608 | 0.5651 |
| `DeepFake-Det-v2-ViT` | ViT-B/16 (`prithivMLmods/Deep-Fake-Det-v2`) | 0.6148 | 0.6136 | 0.6299 | 0.6514 | 0.6291 | 0.6407 | 0.6271 |
| `Ateeqq-SigLIP` | SigLIP (`Ateeqq/ai-vs-human-image-detector`) | 0.6874 | 0.6865 | 0.6802 | 0.6885 | 0.6978 | 0.6894 | 0.6922 |
| `CommunityForensics-ViT` | ViT-S/16 (CVPR'25, 2.7M imgs, `buildborderless`) | 0.7459 | 0.8043 | 0.7278 | 0.6789 | 0.6755 | 0.7183 | 0.6660 |
| `Zero-Shot Qwen4-35B` | Same base MLLM (no Holmes tracks) | 0.7889 | — | 0.7447 | — | — | — | — |
| **`Holmes-VisualProbe` (Standalone)** | **Effort `CLIP-L/336 + DINOv2-L/392` CPU ONNX** | **0.9318** | **0.9334** | **0.9401** | **0.9561** | **0.9404** | **0.9551** | **0.9446** |
| **`Holmes 221B` (Full 4-Track)** | **MLLM + Pure-CPU Physics + Effort ONNX** | **`0.9893`** | **`0.9894`** | **`0.9859`** | **`0.9791`** | **`0.9638`** | **`0.9847`** | **`0.9528`** |

### 2. Holmes 221B Detailed Metrics Across All 7 Benchmark Views

| Benchmark & Attack View | N | Acc@50 | Precision | FPR | F1 | **ROC-AUC** | **EER** | **TPR@FPR5%** | Per-Stratum AUC (`A / B / C / D`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`acad_test400` Sealed Blind (`stripped`)** | 400 | **94.50%** | **95.88%** | **4.00%** | **0.9442** | **`0.9893`** | **5.50%** | **94.50%** | `0.9528 / 0.9979 / 0.9972 / 1.0000` |
| **`acad_test400` Sealed Blind (`raw`)** | 400 | **94.75%** | **94.53%** | **5.50%** | **0.9476** | **`0.9894`** | **5.00%** | **95.00%** | `0.9751 / 0.9990 / 0.9936 / 0.9919` |
| **`acad_dev1000` Primary (`stripped` Q78)** | 1,000 | **94.60%** | **95.51%** | **4.40%** | **0.9455** | **`0.9859`** | **4.60%** | **95.40%** | `0.9735 / 0.9985 / 0.9896 / 0.9823` |
| **`U7` Strictly Unseen Slice (`stripped`)** | 700 | **94.43%** | **95.34%** | **4.57%** | **0.9437** | **`0.9825`** | **5.14%** | **94.86%** | Held out from calibration constants |
| **Stress: Gaussian Blur `σ=1.0 + Q82`** | 300 | **94.00%** | 91.77% | 8.67% | **0.9416** | **`0.9847`** | **6.00%** | **90.67%** | `0.9887 / 0.9954 / 0.9896 / 0.9778` |
| **Stress: Heavy `JPEG Q55`** | 300 | **92.00%** | **94.37%** | **5.33%** | **0.9178** | **`0.9791`** | **7.33%** | **87.33%** | `0.9756 / 1.0000 / 0.9881 / 0.9544` |
| **Stress: Social `WebP Q75`** | 300 | **88.33%** | **97.52%** | **2.00%** | **0.8708** | **`0.9638`** | **8.67%** | **85.33%** | `0.9875 / 0.9945 / 0.9847 / 0.8500` |
| **Stress: Downscale `0.6× + Q82`** | 300 | **87.33%** | **94.44%** | **4.67%** | **0.8623** | **`0.9528`** | **11.33%** | **82.67%** | `0.9870 / 0.9743 / 0.9842 / 0.8267` |

---

## Built-In Demo Cases

Six zero-metadata academic cases are bundled in `platform/demos/` for one-click inspection in the Web UI:

<div align="center">
<table>
  <tr>
    <td align="center"><img src="platform/demos/case_01_df40_faceswap.jpg" height="90" alt="DF40" /><br/><sub><b>DF40 Swap</b><br/>256px Q78</sub></td>
    <td align="center"><img src="platform/demos/case_02_insightface_512.jpg" height="90" alt="InsightFace" /><br/><sub><b>InsightFace</b><br/>512px Portrait</sub></td>
    <td align="center"><img src="platform/demos/case_03_frontier_2026_aigc.jpg" height="90" alt="Seedream-5" /><br/><sub><b>Seedream-5</b><br/>2026 AIGC</sub></td>
    <td align="center"><img src="platform/demos/case_04_flux2_local_edit.jpg" height="90" alt="FLUX.2 Edit" /><br/><sub><b>FLUX.2 Edit</b><br/>Local Edit</sub></td>
    <td align="center"><img src="platform/demos/case_05_authentic_docci.jpg" height="90" alt="DOCCI Real" /><br/><sub><b>DOCCI Real</b><br/>Anti-FP</sub></td>
    <td align="center"><img src="platform/demos/case_06_authentic_portrait.jpg" height="90" alt="Wiki Real" /><br/><sub><b>Wiki Real</b><br/>Anti-FP</sub></td>
  </tr>
</table>
</div>

---

## Quickstart

### Docker (Recommended — Multi-Stage Pure-CPU Image)

The Dockerfile automatically reconstructs both lossless `W8A32` ONNX probes in Stage 1 from the bundled `39 MB` Effort SVD-LoRA adapters in `weights/` and ships a **zero-PyTorch** pure-CPU container in Stage 2:

```bash
git clone https://github.com/Tongshiyan/Holmes.git
cd Holmes

docker build -t holmes-221b .
docker run -d --name holmes-221b -p 8080:8080 \
  -e LLM_BASE_URL="https://api.openai.com/v1" \
  -e LLM_API_KEY="your_api_key" \
  -e LLM_MODEL="Qwen/Qwen3-VL" \
  holmes-221b

# Open http://127.0.0.1:8080 once ready:
curl -fsS http://127.0.0.1:8080/readyz
```

Works with any OpenAI-compatible VLM endpoint (vLLM, SGLang, OpenRouter, OpenAI, DashScope). Models and keys can also be edited live under `Settings → Models`. Set `-e HOLMES_ACCESS_CODE="passcode"` for an optional login gate.

### Local Setup & Offline Pure-CPU Verification

```bash
# 1. Install Node (@deepseek-ai/dsh) & lightweight Python runtime
(cd runtime && npm ci --omit=dev)
python3 -m venv .venv && source .venv/bin/activate
pip install -r runtime/requirements.txt

# 2. (Optional, one-time) Build lossless W8A32 ONNX visual probes into engine/assets/
pip install torch timm onnx onnxscript safetensors
python3 scripts/build_onnx_probe.py

# 3. Offline pure-CPU physics + Effort visual probe check (no API key required)
python3 -c 'import json, sys; sys.path.insert(0, "engine"); import forensic_tools as ft, visual_probe as vp; p=json.loads(ft.analyze_optical_physics("platform/demos/case_04_flux2_local_edit.jpg")["text"]); v=vp.analyze_visual_probe("platform/demos/case_04_flux2_local_edit.jpg", use_daemon=False); print("Physics:", p["regime"], p["vae_rolloff_prob"], "| Effort Probe:", v.get("probe_prob"), v.get("per_model_prob"))'

# 4. Launch standalone Web UI
cp .env.example .env   # fill in LLM_BASE_URL / LLM_API_KEY / LLM_MODEL
set -a && source .env && set +a
sh platform/entrypoint.sh
```

---

## Contributors

| Contributor | Profile / Contact |
| :--- | :--- |
| **Tongshiyan** | [@Tongshiyan](https://github.com/Tongshiyan) |
| **ysusysuxux** | [@ysusysuxux](https://github.com/ysusysuxux) |
| **Jin Zhuo** | [@JinZHUO1230](https://github.com/JinZHUO1230) · `zhuojin1230@sjtu.edu.cn` |

---

## Citation & License

Released under the [MIT License](LICENSE). Built for **Hackbridge × neXus AI Hackathon 2027 (AI Forensics & Deepfake Detection Track)**.

```bibtex
@misc{holmes221b2026,
  title  = {Holmes 221B: Four-Track Orthogonal Forensics with Codec-Invariant Physics, Effort SVD-LoRA Probes, and Parallel 2-View MLLM},
  author = {Tongshiyan and ysusysuxux and zhuojin1230},
  year   = {2026},
  url    = {https://github.com/Tongshiyan/Holmes}
}
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:0d111a,50:c6841c,100:0d111a&height=3&section=footer" width="100%" alt="" />
