<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg" />
  <img src="assets/hero-dark.svg" width="100%" alt="Holmes 221B — Four-Track Orthogonal Explainable AI Image & Deepfake Forensics Agent" />
</picture>

<p>
  <b>English</b> &nbsp;|&nbsp; <a href="README_CN.md">简体中文</a>
</p>

<p>
  <a href="#live-demo">Live Demo</a> &nbsp;·&nbsp;
  <a href="#neural-heatmaps">Heatmaps</a> &nbsp;·&nbsp;
  <a href="#motivation--highlights">Motivation</a> &nbsp;·&nbsp;
  <a href="#architecture">Architecture</a> &nbsp;·&nbsp;
  <a href="#benchmarks">Benchmarks</a> &nbsp;·&nbsp;
  <a href="#quickstart">Quickstart</a> &nbsp;·&nbsp;
  <a href="#contributors--license">Contributors</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Hackbridge%20%C3%97%20neXus-2027-c6841c?style=flat-square" alt="Hackbridge x neXus 2027" />
  <img src="https://img.shields.io/badge/Blind%20Test%20AUC-0.9894-10b981?style=flat-square" alt="Blind Test AUC 0.9894" />
  <img src="https://img.shields.io/badge/Local%20Edit%20AUC-1.0000-a78bfa?style=flat-square" alt="Local Edit AUC 1.0000" />
  <img src="https://img.shields.io/badge/vs%20CVPR'25%20SOTA-%2B24.3%25-f59e0b?style=flat-square" alt="+24.3% vs CVPR25 SOTA" />
  <img src="https://img.shields.io/badge/Runtime-Pure%20CPU%20(0%20GPU)-0ea5e9?style=flat-square" alt="Pure-CPU Runtime" />
  <img src="https://img.shields.io/badge/Private%20Models-Zero-f43f5e?style=flat-square" alt="Zero Private Models" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=flat-square" alt="MIT License" /></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/mascot-deck-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="assets/mascot-deck-light.png" />
  <img src="assets/mascot-deck-dark.png" width="100%" alt="Holmes 221B 6-State Detective Mascot Engine" />
</picture>

</div>

---

## Live Demo

End-to-end live capture on the standalone **Baker Street 221B Workstation** (`FLUX.2` local AI edit, zero metadata):

<div align="center">
  <img src="assets/live-demo-walkthrough.gif" width="96%" alt="Holmes 221B Live End-to-End Investigation Walkthrough" />
</div>

<br/>

<table>
  <tr>
    <td width="50%" align="center">
      <a href="assets/live-workstation-home.jpg"><img src="assets/live-workstation-home.jpg" width="100%" alt="Workstation Home" /></a>
      <sub><b>1. Baker Street 221B Workbench</b> — 6 one-click zero-metadata cases & live mascot.</sub>
    </td>
    <td width="50%" align="center">
      <a href="assets/live-telemetry-verdict.jpg"><img src="assets/live-telemetry-verdict.jpg" width="100%" alt="4-Track Telemetry and Verdict" /></a>
      <sub><b>2. 4-Track Telemetry &amp; Caseboard</b> — Orthogonal sub-scores (<code>88% / 70.6% / 96.1% → 97%</code>).</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="assets/live-reasoning-chain.jpg"><img src="assets/live-reasoning-chain.jpg" width="100%" alt="Visual Reasoning Chain" /></a>
      <sub><b>3. Transparent Reasoning Chain (CoT)</b> — Auditable step-by-step tool trace & deductions.</sub>
    </td>
    <td width="50%" align="center">
      <a href="assets/live-lightbox-compare.jpg"><img src="assets/live-lightbox-compare.jpg" width="100%" alt="Original vs Inferno Heatmap Lightbox" /></a>
      <sub><b>4. Interactive Heatmap Lightbox</b> — Side-by-side Original vs. Effort W8A32 Inferno Map (<code>1×–2.6×</code>).</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>Obsidian Dark ⇄ Parchment Light Dual Theme & Evidence Dossier Preview</b></summary>
<br/>
<table>
  <tr>
    <td width="50%" align="center">
      <a href="assets/live-evidence-report.jpg"><img src="assets/live-evidence-report.jpg" width="100%" alt="Obsidian Dark Dossier" /></a>
      <sub><b>Obsidian Dark</b> — 1:1 evidence filmstrip & one-click HTML/PDF Dossier export.</sub>
    </td>
    <td width="50%" align="center">
      <a href="assets/live-light-theme.jpg"><img src="assets/live-light-theme.jpg" width="100%" alt="Parchment Light Theme" /></a>
      <sub><b>Parchment Light</b> — Instant theme toggle across verdict cards, report, and Caseboard.</sub>
    </td>
  </tr>
</table>
</details>

---

## Neural Heatmaps

Unretouched outputs generated live on **pure CPU** by our deployed `W8A32` ONNX probe (`0.65 CLIP-L/336 + 0.35 DINOv2-L/392` Effort SVD-LoRA) across all 4 forensic subtypes—from blazing hotspots on forgeries to an ice-cold `0.4%` response on authentic photography:

<div align="center">
  <a href="assets/forensic-heatmap-showcase.jpg">
    <img src="assets/forensic-heatmap-showcase.jpg" width="100%" alt="Real Pixel-Aligned Neural Forgery Heatmaps" />
  </a>
</div>

---

## Motivation & Highlights

- **VLMs miss sub-pixel cues:** General multimodal LLMs drop to `0.74–0.79` ROC-AUC on stripped 256px deepfakes and local edits.
- **Public detectors collapse under recompression:** `CommunityForensics-ViT` (CVPR'25) drops from `0.804` raw to `0.746` stripped and `0.666` under `0.6×` downscaling.
- **Black-box scores aren't auditable:** Real verification requires localized heatmaps, 1:1 crops, and explicit reasoning chains.

**Our Answer — Four Strictly Isolated Orthogonal Tracks (Zero Private Models · Zero GPU at Runtime):**

- **Track 1 · Parallel 2-View MLLM:** Runs holistic inspection and 1:1 natural-color crops in parallel, resolving disagreements via a tool-free blind arbiter without ever leaking detector scores into the prompt.
- **Track 2 · ~120 ms Pure-CPU Physics:** Training-free 2D Dihedral antisymmetric `M − M_EE` (annihilates JPEG `8×8` & WebP `4×4`), Rayleigh `PLV-16`, `H4` comb peaks, Bayer CFA veto, and 228 KB YuNet Face X-Ray.
- **Track 3 · Effort SVD-LoRA Pure-CPU ONNX (`0.0s` Net Latency):** Rank-32 residual subspaces on `CLIP-L/336 + DINOv2-L/392` exported to lossless `W8A32` ONNX (`r ≥ 0.9996`), running concurrently with Track 1 to emit pixel-aligned Inferno heatmaps (`39 MB` FP16 adapters in `weights/`).
- **Track 4 · Bayesian Log-Odds MAP:** Zero-leakage calibrated fusion (`z = 0.78·z₃ₜ + 0.22·zₚ`) with adaptive `Q ≤ 64`, `WebP`, blur, and downscale shields.

---

## Architecture

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/architecture-light.svg" />
  <img src="assets/architecture-dark.svg" width="100%" alt="Holmes 221B Four-Track Orthogonal Forensics Architecture" />
</picture>
</div>

---

## Benchmarks

Evaluated on **1,400 resolution-matched images across 30 generators** (`DF40`, `DeepFakeFace`, 2025–2026 T2I, `FLUX.2`/`Qwen-Image-Edit`). All `test400` numbers are strict **one-shot sealed blind** results; full breakdown in **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**.

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/benchmarks-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/benchmarks-light.svg" />
  <img src="assets/benchmarks-dark.svg" width="100%" alt="Holmes 221B Benchmark Comparison and Adversarial Robustness" />
</picture>
</div>

### Head-to-Head vs. Public Open-Source Detectors (`ROC-AUC` ↑)

| Model / System | Source / Backbone | Blind `test400` (`str`) | Blind `test400` (`raw`) | `dev1000` (`str`) | `JPEG Q55` | `WebP Q75` | `Blur σ=1.0` | `Scale 0.6×` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `dima806-Deepfake-ViT` | ViT-B/16 (`dima806`) | 0.4587 | 0.4638 | 0.4188 | 0.4042 | 0.4060 | 0.4196 | 0.4214 |
| `Organika-SDXL-Swin` | Swin-Base (`Organika`) | 0.5285 | 0.5945 | 0.5183 | 0.4974 | 0.5426 | 0.5262 | 0.5469 |
| `umm-maybe-AI` | Swin-Base (`umm-maybe`) | 0.5832 | 0.5618 | 0.6040 | 0.5750 | 0.5739 | 0.5608 | 0.5651 |
| `DeepFake-Det-v2-ViT` | ViT-B/16 (`prithivMLmods`) | 0.6148 | 0.6136 | 0.6299 | 0.6514 | 0.6291 | 0.6407 | 0.6271 |
| `Ateeqq-SigLIP` | SigLIP (`Ateeqq`) | 0.6874 | 0.6865 | 0.6802 | 0.6885 | 0.6978 | 0.6894 | 0.6922 |
| `CommunityForensics-ViT` | ViT-S/16 (CVPR'25, 2.7M) | 0.7459 | 0.8043 | 0.7278 | 0.6789 | 0.6755 | 0.7183 | 0.6660 |
| `Zero-Shot Qwen4-35B` | Base MLLM only | 0.7889 | — | 0.7447 | — | — | — | — |
| **`Holmes-VisualProbe`** | **Effort Dual-Encoder CPU ONNX** | **0.9318** | **0.9334** | **0.9401** | **0.9561** | **0.9404** | **0.9551** | **0.9446** |
| **`Holmes 221B` (4-Track)** | **MLLM + Physics + Effort ONNX** | **`0.9893`** | **`0.9894`** | **`0.9859`** | **`0.9791`** | **`0.9638`** | **`0.9847`** | **`0.9528`** |

<details>
<summary><b>Full 7-Split Metrics for Holmes 221B (Acc · Prec · FPR · F1 · EER · TPR@5% · Per-Stratum AUC)</b></summary>
<br/>

| Benchmark & Attack View | N | Acc@50 | Prec | FPR | F1 | **ROC-AUC** | **EER** | **TPR@5%** | Stratum AUC (`A / B / C / D`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`acad_test400` Blind (`stripped`)** | 400 | **94.50%** | **95.88%** | **4.00%** | **0.9442** | **`0.9893`** | **5.50%** | **94.50%** | `0.9528 / 0.9979 / 0.9972 / 1.0000` |
| **`acad_test400` Blind (`raw`)** | 400 | **94.75%** | **94.53%** | **5.50%** | **0.9476** | **`0.9894`** | **5.00%** | **95.00%** | `0.9751 / 0.9990 / 0.9936 / 0.9919` |
| **`acad_dev1000` (`stripped` Q78)** | 1,000 | **94.60%** | **95.51%** | **4.40%** | **0.9455** | **`0.9859`** | **4.60%** | **95.40%** | `0.9735 / 0.9985 / 0.9896 / 0.9823` |
| **`U7` Strictly Unseen (`stripped`)** | 700 | **94.43%** | **95.34%** | **4.57%** | **0.9437** | **`0.9825`** | **5.14%** | **94.86%** | Held out from calibration |
| **Stress: Blur `σ=1.0 + Q82`** | 300 | **94.00%** | 91.77% | 8.67% | **0.9416** | **`0.9847`** | **6.00%** | **90.67%** | `0.9887 / 0.9954 / 0.9896 / 0.9778` |
| **Stress: Heavy `JPEG Q55`** | 300 | **92.00%** | **94.37%** | **5.33%** | **0.9178** | **`0.9791`** | **7.33%** | **87.33%** | `0.9756 / 1.0000 / 0.9881 / 0.9544` |
| **Stress: Social `WebP Q75`** | 300 | **88.33%** | **97.52%** | **2.00%** | **0.8708** | **`0.9638`** | **8.67%** | **85.33%** | `0.9875 / 0.9945 / 0.9847 / 0.8500` |
| **Stress: Downscale `0.6× + Q82`** | 300 | **87.33%** | **94.44%** | **4.67%** | **0.8623** | **`0.9528`** | **11.33%** | **82.67%** | `0.9870 / 0.9743 / 0.9842 / 0.8267` |

</details>

---

## Quickstart

Multi-stage `Dockerfile` auto-builds lossless `W8A32` ONNX probes from the `39 MB` adapters in `weights/` and ships a **zero-PyTorch pure-CPU** container compatible with any OpenAI-compatible VLM endpoint:

```bash
git clone https://github.com/Tongshiyan/Holmes.git && cd Holmes
docker build -t holmes-221b .
docker run -d --name holmes-221b -p 8080:8080 \
  -e LLM_BASE_URL="https://api.openai.com/v1" \
  -e LLM_API_KEY="your_api_key" \
  -e LLM_MODEL="Qwen/Qwen3-VL" \
  holmes-221b
# Open http://127.0.0.1:8080 once `curl -fsS http://127.0.0.1:8080/readyz` passes
```

<details>
<summary><b>Local Development & Offline Pure-CPU Smoke Test (No API Key Needed)</b></summary>

```bash
(cd runtime && npm ci --omit=dev)
python3 -m venv .venv && source .venv/bin/activate && pip install -r runtime/requirements.txt

# One-time: build W8A32 ONNX probes into engine/assets/
pip install torch timm onnx onnxscript safetensors && python3 scripts/build_onnx_probe.py

# Offline pure-CPU physics + Effort probe verification
python3 -c 'import json,sys; sys.path.insert(0,"engine"); import forensic_tools as ft, visual_probe as vp; p=json.loads(ft.analyze_optical_physics("platform/demos/case_04_flux2_local_edit.jpg")["text"]); v=vp.analyze_visual_probe("platform/demos/case_04_flux2_local_edit.jpg",use_daemon=False); print(p["regime"], v.get("probe_prob"), v.get("per_model_prob"))'

# Launch Web UI
cp .env.example .env && set -a && source .env && set +a && sh platform/entrypoint.sh
```

</details>

---

## Contributors & License

| Contributor | Profile / Contact |
| :--- | :--- |
| **Tongshiyan** | [@Tongshiyan](https://github.com/Tongshiyan) |
| **ysusysuxux** | [@ysusysuxux](https://github.com/ysusysuxux) |
| **Jin Zhuo** | [@JinZHUO1230](https://github.com/JinZHUO1230) · `zhuojin1230@sjtu.edu.cn` |

Released under the [MIT License](LICENSE) for **Hackbridge × neXus AI Hackathon 2027 (AI Forensics & Deepfake Detection Track)**.

<details>
<summary><b>BibTeX Citation</b></summary>

```bibtex
@misc{holmes221b2026,
  title  = {Holmes 221B: Four-Track Orthogonal Forensics with Codec-Invariant Physics, Effort SVD-LoRA Probes, and Parallel 2-View MLLM},
  author = {Tongshiyan and ysusysuxux and zhuojin1230},
  year   = {2026},
  url    = {https://github.com/Tongshiyan/Holmes}
}
```

</details>
