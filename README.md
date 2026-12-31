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
  <img src="https://img.shields.io/badge/Blind%20Test%20AUC-0.9845-10b981?style=flat-square" alt="Blind Test AUC 0.9845" />
  <img src="https://img.shields.io/badge/Pure--CPU%20Physics-~120ms-0ea5e9?style=flat-square" alt="Pure-CPU Physics 120ms" />
  <img src="https://img.shields.io/badge/Private%20Detectors-Zero-f43f5e?style=flat-square" alt="Zero Private Detectors" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Node-24.18-339933?style=flat-square" alt="Node 24" />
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
<sub>6-state detective mascot integrated into the standalone Baker Street 221B Web UI, transitioning live with agent reasoning, tool execution, and verdicts.</sub>
</div>

---

## Motivation

Detecting AI-generated images and deepfakes in the wild runs into two complementary failure modes:

- **General VLMs cannot see sub-pixel signals.** Strong multimodal models reason well about high-level semantics, yet struggle on low-resolution video face-swaps, subtle reenactments, and seamless instruction-based local edits—scoring only **`0.7447` ROC-AUC** (`0%` recall on DF40 reenactment) once metadata is stripped and images are JPEG-recompressed.
- **Supervised black-box detectors overfit and fail silently.** Trained forgery classifiers often latch onto generator or dataset shortcuts, output opaque probabilities without evidence, and break down when social platforms strip EXIF headers or apply aggressive JPEG (`Q55`), WebP (`VP8`), Gaussian blur, or downsampling.

**Core Thesis:** Instead of training another fragile black-box classifier, Holmes pairs any general OpenAI-compatible VLM with **~120 ms of training-free, codec-orthogonal classical optics, Fourier phase, and geometric physics**—kept strictly orthogonal during VLM inspection to prevent numerical anchoring bias, then fused via Bayesian log-odds MAP.

---

## Highlights

- **Zero Private Neural Classifiers:** Uses only a general OpenAI-compatible VLM plus pure-CPU NumPy / OpenCV / RapidOCR and a 228 KB OpenCV YuNet detector. Every physical normalization constant is frozen strictly unsupervised (zero labels).
- **Codec-Orthogonal Pure-CPU Physics (`v33`, ~120 ms/img):**
  - **7-View 2D Dihedral Antisymmetric Odd-8 (`M − M_EE`)**: Algebraically annihilates both JPEG `8×8` DCT-II and WebP VP8 `4×4` in-loop deblocking simultaneously, exposing DiT/VAE upsampling residuals even after WebP transcoding.
  - **Rayleigh-Exact `PLV-16` & `H4` Sub-Harmonic Comb**: Measures complex phase locking on `16×16` odd harmonics (mathematically orthogonal to JPEG `8×8` and Bayer `4×4`), paired with scale-invariant `(f16, 3f16)` comb peaks for unknown downscaling.
  - **Multi-Scale Bayer Green-Excess, Dual Optical Innocence Veto & YuNet Face X-Ray**: Separates real camera CFA optics from synthetic textures and exposes low-res face-swap blending seams without trained weights.
- **Zero-Overfitting 1,400-Image Academic Benchmark:** 1:1 resolution-aligned across 30 generators (`DF40`, `DeepFakeFace`, `OpenFake` 2025–2026 T2I, `FLUX.2`/`Qwen-Image-Edit` local edits), reaching **`0.9845` ROC-AUC** on the 400-image sealed blind test and **`0.9820` ROC-AUC** on the strictly unseen 700-image split (`+0.2348` over pure VLM).
- **Explainable Forensics & Dossier Export:** Streams 1:1 ocular, seam, and text crops (`ForensicZoom` / `TextPecker`), normalized `[x1, y1, x2, y2]` overlays, per-track telemetry, and prosecutor-vs-defender reasoning into a printable HTML/PDF forensic report.
- **Standalone Baker Street 221B Web Platform:** Built natively on `@deepseek-ai/dsh@0.2.2-alpha.3` with Obsidian Dark and Parchment Light themes, live 6-state mascot, right-sidebar Caseboard, and 6 one-click zero-metadata demo cases.

---

## Architecture

```mermaid
flowchart LR
    IMG(["Input Image<br/>Raw / Stripped / Q55 / WebP / Blur / 0.6x"]) --> R{"Resolution & Codec Router<br/>Turn-0 Provenance + Q_est"}

    subgraph T1 ["Track-1: Parallel 2-View MLLM"]
        P1["Pass-1A Holistic || Pass-1B 1:1 Detail<br/>(2x Lanczos / ForensicZoom / In-Focus Crop)"]
        P2["Pass-2 Tool-Free Blind Arbiter<br/>(0.85*median + 0.15*mean)"]
        P3["Pass-3 Bounded Face Audit<br/>(|Delta z| <= 0.80 on [40, 60])"]
        P1 --> P2 --> P3
    end

    subgraph T2 ["Track-2: ~120ms Pure-CPU Physics"]
        L["Low <= 280px: YuNet Face X-Ray + nyq_md + Dual Veto"]
        M["Mid <= 550px: Core-4 + fb_lp_diff + y_minus_cd_l1 + es_d21"]
        H["High > 550px: Bayer CFA + 2D Dihedral M-M_EE + PLV-16 + H4 Comb"]
    end

    subgraph T3 ["Track-3: Bayesian MAP & Guards"]
        MAP["4-Hypothesis Log-Odds MAP<br/>max(H1, H2, H3) + Tail(H4) + Bayer Veto"]
        G["4x Shields: Q<=64 | WebP VP8 | Blur es_d21 | Scale <180px"]
        MAP --> G
    end

    R --> P1
    R --> L
    R --> M
    R --> H
    P3 --> MAP
    L --> MAP
    M --> MAP
    H --> MAP
    G --> OUT(["Verdict + Telemetry + 1:1 Evidence + Printable Dossier"])
```

1. **Track-1 (Visual Reasoning):** Runs holistic and 1:1 natural-color detail views in parallel without injecting raw physics numbers into the prompt (eliminating anchoring bias), escalating disagreements to a tool-free symmetric arbiter (`Pass-2`) and borderline faces to a trust-region deep audit (`Pass-3`).
2. **Track-2 (Pure-CPU Physics):** Routes images by resolution and codec header into unsupervised, domain-shortcut-audited classical signal channels (~120 ms/img, zero GPU).
3. **Track-3 (Orthogonal Fusion):** Combines both tracks via 4-hypothesis Bayesian log-odds MAP with automatic guards for heavy JPEG compression, WebP VP8 deblocking, Gaussian blur, and downscaling.

---

## Benchmarks

Evaluated end-to-end across 4 forgery strata (30 generators/sources). All `stripped` sets undergo full metadata removal + max-edge `1440px` + JPEG `Q78` recompression. See **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)** for the full `v0 → v33` progression, per-stratum breakdown, and falsified features archive.

| Benchmark & View | Version | Acc@50 | Precision | FPR | **ROC-AUC** | **EER** | **TPR@FPR5%** | Highlights |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `acad_dev1000` (`stripped` Q78) | `v0` Pure VLM Baseline | 66.8% | 88.9% | 4.8% | `0.7447` | 34.8% | 38.4% | Stratum A = `0.513`, D = `0.587` |
| `acad_dev1000` (`stripped` Q78) | **`v28` Multi-Scale Apex** | **92.5%** | **93.6%** | **6.2%** | **`0.9795`** | **7.6%** | **90.2%** | Unseen 700 AUC = **`0.9820`** (`+0.2348`) |
| `acad_test400` Sealed Blind (`stripped`) | **`v25 / v30` Apex** | **92.8%** | **94.8%** | **5.0%** | **`0.9845`** | **6.5%** | **90.5%** | `B = 0.9954`; `0%` FPR on Wiki & CelebDF |
| `acad_test400` Sealed Blind (`raw`) | **`v28` Multi-Scale Apex** | **93.0%** | **93.4%** | **6.5%** | **`0.9778`** | **7.5%** | **90.0%** | `B = 0.9894`; `D = 100%` TPR (`40/40`) |
| Stress: Heavy `JPEG Q55` (`dev300`) | `v26 / v30` Dual-Veto | **88.7%** | 92.0% | 7.3% | **`0.9460`** | 12.0% | **82.0%** | `B = 0.9858` (`0%` FPR), `D = 0.8989` |
| Stress: Social `WebP Q75` (`dev300`) | `v25 / v31` Dihedral VP8 | **81.7%** | **96.0%** | **2.7%** | **`0.9190`** | 16.7% | **69.3%** | `v31` 2D Dihedral lifts `A = 0.9240` |
| Stress: `Blur σ=1.0` / `Scale 0.6×` | `v25 / v27` Shields | 84.3% / 80.0% | 79.9% / 86.9% | 23.3% / 10.7% | **`0.9441` / `0.8615`** | 11.3% / 22.7% | 79.3% / 46.7% | `Blur B: 0.709 → 0.937`; `Scale A: 0.925` |

<sub>This repository ships <code>v33</code> (clean <code>v28/v30</code> base + <code>v32</code> 7-view 2D Dihedral <code>M − M_EE</code> + <code>v33</code> compressed low-res pruning).</sub>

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

### Docker (Recommended)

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

Works with any OpenAI-compatible VLM endpoint (vLLM, SGLang, OpenRouter, OpenAI, DashScope). Models and keys can also be edited live under `Settings → Models`. Set `-e HOLMES_ACCESS_CODE="passcode"` to enable an optional login gate.

### Local Setup & Offline CPU Physics Check

```bash
# Install Node (@deepseek-ai/dsh) & lightweight Python dependencies (no PyTorch / GPU required)
(cd runtime && npm ci --omit=dev)
python3 -m venv .venv && source .venv/bin/activate
pip install -r runtime/requirements.txt

# 1. Offline ~120ms pure-CPU physics check (no API key required)
python3 -c 'import json, sys; sys.path.insert(0, "engine"); import forensic_tools as ft; r=json.loads(ft.analyze_optical_physics("platform/demos/case_04_flux2_local_edit.jpg")["text"]); print({k:r[k] for k in ("regime","physics_anomaly_prob","vae_rolloff_prob","plv16_prob")})'

# 2. Launch standalone Web UI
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
  title  = {Holmes 221B: Codec-Orthogonal Pure-CPU Physics and Parallel 2-View MLLM for Explainable Deepfake and AIGC Forensics},
  author = {Tongshiyan and ysusysuxux and zhuojin1230},
  year   = {2026},
  url    = {https://github.com/Tongshiyan/Holmes}
}
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:0d111a,50:c6841c,100:0d111a&height=3&section=footer" width="100%" alt="" />
