# 📊 Holmes 221B — Official Academic Benchmark & Competitor Comparison

> **Zero-Leakage Protocol**: Zero proprietary/private black-box forgery classifiers. Unsupervised classical physics constants and Track-3 calibration bias (`b0 = +0.617`) are frozen strictly on `acad_dev300` (disjoint from the 700-image `U7` split and completely disjoint from the 400-image `acad_test400` blind set). The Track-3 dual-encoder Effort SVD-LoRA visual probe (`CLIP-ViT-L/14@336` + `DINOv2-ViT-L/14@392`) is trained on a strictly disjoint 14K academic corpus with verified **0 image / 0 video-identity / 0 source-SHA256 overlap** against every evaluation file, and evaluated using the exact deployed pure-CPU **`MatMulNBits W8A32` ONNX** binaries.

---

## 1. 1,400-Image Four-Stratum Academic Benchmark

To eliminate format/resolution shortcuts and label noise, we constructed a 1:1 resolution- and scene-matched four-stratum benchmark spanning **30 mainstream generators and authentic photographic sources**:

| Stratum | Resolution | Forgery Sources (Positive, 50%) | Authentic Sources (Negative, 50%) | Core Challenge |
| :--- | :---: | :--- | :--- | :--- |
| **A · Video Face-Swap & Reenactment** | `224–256px` | DF40 7 Face-Swaps (`inswap`, `simswap`, `blendface`, `e4s`, `deepfacelab`, `uniface`, `fsgan`) + 5 Reenactments (`hyperreenact`, `sadtalker`, `lia`, `facevid2vid`, `tpsm`) | Celeb-DF real video frames + DF40 `deepfacelab/real` (strictly 1 frame/video) | Extreme low resolution; VLM-only baseline gets **0% TPR** on DF40 reenactment |
| **B · 512px Portrait & Talking Head** | `~512px` | `DeepFakeFace` InsightFace swap + SD face inpainting + DF40 `heygen_new/fake` | `DeepFakeFace` modern color `wiki` (`year ≥ 2008`) + `heygen_new/real` | Authentic news/event backgrounds & crisp background text mislead VLMs |
| **C · 2025–2026 Frontier AIGC (T2I)** | `≥ 512px` | `OpenFake core/test` OOD (`gpt-image-2/1.5`, `nano-banana-pro`, `midjourney-7`, `flux.2-klein-9b`, `z-image-turbo`, `seedream-v5.0`, `ernie-image`, `sora-2`, `recraft-v3`, `aurora`, `lumina`, `ideogram-2.0`, `veo-3`) | `OpenFake docci` high-resolution natural photography | Photorealistic lighting & shallow-DoF bokeh cause false positives |
| **D · Instruction-Based Local AI Edit** | `≥ 512px` | `OpenFake supplement_edit v2.1` (`FLUX.2-dev`, `FLUX.2-klein-9B`, `Qwen-Image-Edit-2511`: 60% portrait edits + 40% object edits) | Strictly `source_sha256`-disjoint authentic source photos | 70–95% of pixels remain unmodified authentic camera content |

### Splits & Adversarial Views
- **`acad_dev1000` (1,000 images: 500 Real / 500 Fake)**
  - `acad_dev300` (300 images): Calibration slice.
  - **Unseen `U7` (700 images)**: Strictly held-out slice auditing zero-overfitting generalization.
- **`acad_test400` (400 images: 200 Real / 200 Fake)**: Sealed blind test set (one-shot evaluation, zero tuning).
- **Views**:
  - `raw`: Intact original bytes.
  - `stripped`: Full metadata removal (EXIF/XMP/PNG/C2PA/GB45438 wiped) + max-edge `1440px` + JPEG `Q78` recompression.
- **4 Adversarial Social-Media Stress Views (`acad_dev300`, 300 images each)**:
  1. **Heavy JPEG `Q55`**
  2. **Social WebP `Q75`** (`VP8 4×4` DCT + in-loop deblocking)
  3. **Gaussian Blur `σ=1.0 + Q82`**
  4. **Downscale `0.6× + Q82`** (shrinking Stratum A crops down to `~153px`)

---

## 2. Head-to-Head Comparison Against Public Open-Source Detectors

All 6 public Hugging Face detectors were evaluated on the exact same image files using their official `AutoImageProcessor` and label mappings (`id2label` verified per model). We report threshold-independent **`ROC-AUC` ↑** and **`EER` ↓** across all 7 splits so comparisons are strictly fair regardless of each model's default calibration threshold.

### 2.1 Threshold-Free `ROC-AUC` ↑ Across All 7 Views

| Model / System | Hugging Face / Source | `test400` (`str`) | `test400` (`raw`) | `dev1000` (`str`) | `JPEG Q55` | `WebP Q75` | `Blur σ=1.0` | `Scale 0.6×` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `dima806-Deepfake-ViT` | `dima806/deepfake_vs_real_image_detection` | 0.4587 | 0.4638 | 0.4188 | 0.4042 | 0.4060 | 0.4196 | 0.4214 |
| `Organika-SDXL-Swin` | `Organika/sdxl-detector` | 0.5285 | 0.5945 | 0.5183 | 0.4974 | 0.5426 | 0.5262 | 0.5469 |
| `umm-maybe-AI` | `umm-maybe/AI-image-detector` | 0.5832 | 0.5618 | 0.6040 | 0.5750 | 0.5739 | 0.5608 | 0.5651 |
| `DeepFake-Det-v2-ViT` | `prithivMLmods/Deep-Fake-Detector-v2-Model` | 0.6148 | 0.6136 | 0.6299 | 0.6514 | 0.6291 | 0.6407 | 0.6271 |
| `Ateeqq-SigLIP` | `Ateeqq/ai-vs-human-image-detector` | 0.6874 | 0.6865 | 0.6802 | 0.6885 | 0.6978 | 0.6894 | 0.6922 |
| `CommunityForensics-ViT` | `buildborderless/CommunityForensics-DeepfakeDet-ViT` (CVPR'25) | 0.7459 | 0.8043 | 0.7278 | 0.6789 | 0.6755 | 0.7183 | 0.6660 |
| `Zero-Shot Qwen4-35B` | Same base MLLM (no Holmes tracks) | 0.7889 | — | 0.7447 | — | — | — | — |
| **`Holmes-VisualProbe` (Standalone)** | **Effort `CLIP-L/336 + DINOv2-L/392` Pure-CPU ONNX** | **0.9318** | **0.9334** | **0.9401** | **0.9561** | **0.9404** | **0.9551** | **0.9446** |
| **`Holmes 221B` (Full 4-Track)** | **MLLM + Pure-CPU Physics + Effort ONNX** | **`0.9893`** | **`0.9894`** | **`0.9859`** | **`0.9791`** | **`0.9638`** | **`0.9847`** | **`0.9528`** |

### 2.2 Sealed Blind `acad_test400 (stripped)` Full Metric Comparison

| Model / System | Acc@50 | Precision | FPR | F1 (Fake) | **ROC-AUC** | **EER** | **TPR@FPR5%** | Stratum A | Stratum B | Stratum C | Stratum D |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `dima806-Deepfake-ViT` | 50.25% | 50.57% | 21.50% | 0.3066 | 0.4587 | 56.00% | 4.00% | 0.5407 | 0.4726 | 0.2143 | 0.5463 |
| `Organika-SDXL-Swin` | 49.25% | 48.95% | 36.50% | 0.4082 | 0.5285 | 49.50% | 6.50% | 0.4120 | 0.4251 | 0.6686 | 0.5238 |
| `umm-maybe-AI` | 55.00% | 56.02% | 36.50% | 0.5082 | 0.5832 | 44.00% | 4.50% | 0.3997 | 0.6705 | 0.7728 | 0.4372 |
| `DeepFake-Det-v2-ViT` | 54.50% | 52.81% | 75.50% | 0.6500 | 0.6148 | 41.00% | 8.00% | 0.7074 | 0.5294 | 0.6817 | 0.4956 |
| `Ateeqq-SigLIP` | 62.00% | 65.79% | 26.00% | 0.5682 | 0.6874 | 36.50% | 18.50% | 0.7366 | 0.5065 | 0.8574 | 0.5225 |
| `CommunityForensics-ViT` (CVPR'25) | 58.25% | 97.14% | 0.50% | 0.2894 | 0.7459 | 32.00% | 36.50% | 0.7506 | 0.7435 | 0.8715 | 0.5956 |
| `Zero-Shot Qwen4-35B` | 69.80% | 96.50% | 1.50% | 0.5750 | 0.7889 | 32.00% | 44.50% | 0.4630 | 0.8400 | 0.9850 | 0.7040 |
| **`Holmes-VisualProbe` (ONNX Only)** | **88.00%** | 91.76% | 7.50% | **0.8743** | **0.9318** | **12.00%** | **77.00%** | 0.9027 | 0.9917 | 0.9328 | 0.9125 |
| **`Holmes 221B` (Full 4-Track)** | **`94.50%`** | **`95.88%`** | **`4.00%`** | **`0.9442`** | **`0.9893`** | **`5.50%`** | **`94.50%`** | **`0.9528`** | **`0.9979`** | **`0.9972`** | **`1.0000`** |

---

## 3. Holmes 221B Complete Official Pure-CPU ONNX Results

Every figure below is measured end-to-end using the exact deployed pure-CPU `W8A32` ONNX visual probe (`holmes_probe_clip_l336_336_w8a32.onnx:0.65` + `holmes_probe_dinov2_l392_392_w8a32.onnx:0.35`, `b0 = +0.617`, `alpha = 0.22`).

| Benchmark & View | N | Acc@50 | Precision | FPR | F1 (Fake) | **ROC-AUC** | **EER** | **TPR@FPR5%** | Stratum A | Stratum B | Stratum C | Stratum D |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`acad_test400` Sealed Blind (`stripped`)** | 400 | **94.50%** | **95.88%** | **4.00%** | **0.9442** | **`0.9893`** | **5.50%** | **94.50%** | 0.9528 | 0.9979 | 0.9972 | **1.0000** |
| **`acad_test400` Sealed Blind (`raw`)** | 400 | **94.75%** | **94.53%** | **5.50%** | **0.9476** | **`0.9894`** | **5.00%** | **95.00%** | 0.9751 | **0.9990** | 0.9936 | 0.9919 |
| **`acad_dev1000` Primary (`stripped` Q78)** | 1,000 | **94.60%** | **95.51%** | **4.40%** | **0.9455** | **`0.9859`** | **4.60%** | **95.40%** | 0.9735 | 0.9985 | 0.9896 | 0.9823 |
| **`U7` Strictly Unseen Slice (`stripped`)** | 700 | **94.43%** | **95.34%** | **4.57%** | **0.9437** | **`0.9825`** | **5.14%** | **94.86%** | — | — | — | — |
| **Stress: Gaussian Blur `σ=1.0 + Q82`** | 300 | **94.00%** | 91.77% | 8.67% | **0.9416** | **`0.9847`** | **6.00%** | **90.67%** | 0.9887 | 0.9954 | 0.9896 | 0.9778 |
| **Stress: Heavy `JPEG Q55`** | 300 | **92.00%** | **94.37%** | **5.33%** | **0.9178** | **`0.9791`** | **7.33%** | **87.33%** | 0.9756 | **1.0000** | 0.9881 | 0.9544 |
| **Stress: Social `WebP Q75`** | 300 | **88.33%** | **97.52%** | **2.00%** | **0.8708** | **`0.9638`** | **8.67%** | **85.33%** | 0.9875 | 0.9945 | 0.9847 | 0.8500 |
| **Stress: Downscale `0.6× + Q82`** | 300 | **87.33%** | **94.44%** | **4.67%** | **0.8623** | **`0.9528`** | **11.33%** | **82.67%** | 0.9870 | 0.9743 | 0.9842 | 0.8267 |

---

## 4. Runtime Footprint & Deployment Efficiency

| Component | Footprint | 2-CPU Wall Latency | Notes |
| :--- | :---: | :---: | :--- |
| **Track-1 · Parallel 2-View MLLM** | Remote OpenAI-compatible API | `~6.5–7.5 s` | Network I/O bound (`Pass-1A ∥ Pass-1B`) |
| **Track-2 · Pure-CPU Classical Physics** | `< 250 KB` (`YuNet` ONNX + NumPy/OpenCV) | `~120 ms` | Runs in Turn-0 |
| **Track-3 · Dual-Encoder Effort `W8A32` ONNX** | `306 MB` + `307 MB` (`~1.1 GiB` shared RSS) | `~5.4 s` (**`0.0 s` net added**) | Executes concurrently with Track-1 on idle CPUs via warm localhost daemon |
| **GitHub Adapter Weights (`weights/`)** | `19.6 MB` + `19.6 MB` (`39.1 MB` total) | Rebuilds `W8A32` ONNX in `~60 s` | Exact FP16 low-rank `ΔW` (`|Δlogit| ≤ 0.0034` vs full checkpoint) |
