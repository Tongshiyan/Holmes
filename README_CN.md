<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg" />
  <img src="assets/hero-dark.svg" width="100%" alt="Holmes 221B — 四轨正交可解释 AI 图像与 Deepfake 鉴真工作台" />
</picture>

<p>
  <a href="README.md">English</a> &nbsp;|&nbsp; <b>简体中文</b>
</p>

<p>
  <a href="#实机演示">实机演示</a> &nbsp;·&nbsp;
  <a href="#神经异常热力图">神经热力图</a> &nbsp;·&nbsp;
  <a href="#研究动机与核心亮点">动机与亮点</a> &nbsp;·&nbsp;
  <a href="#系统架构">系统架构</a> &nbsp;·&nbsp;
  <a href="#评测与开源横评">评测与横评</a> &nbsp;·&nbsp;
  <a href="#快速启动">快速启动</a> &nbsp;·&nbsp;
  <a href="#贡献者与协议">贡献者</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Hackbridge%20%C3%97%20neXus-2027-c6841c?style=flat-square" alt="Hackbridge x neXus 2027" />
  <img src="https://img.shields.io/badge/%E5%AF%86%E5%B0%81%E7%9B%B2%E6%B5%8B%20AUC-0.9894-10b981?style=flat-square" alt="密封盲测 AUC 0.9894" />
  <img src="https://img.shields.io/badge/%E5%B1%80%E9%83%A8%E6%94%B9%E5%9B%BE%20AUC-1.0000-a78bfa?style=flat-square" alt="局部改图 AUC 1.0000" />
  <img src="https://img.shields.io/badge/%E9%A2%86%E5%85%88%20CVPR'25%20SOTA-%2B24.3%25-f59e0b?style=flat-square" alt="领先 CVPR25 SOTA +24.3%" />
  <img src="https://img.shields.io/badge/%E8%BF%90%E8%A1%8C%E6%97%B6-%E7%BA%AF%20CPU%20(%E9%9B%B6%20GPU)-0ea5e9?style=flat-square" alt="纯 CPU 运行时" />
  <img src="https://img.shields.io/badge/%E7%A7%81%E6%9C%89%E6%A3%80%E6%B5%8B%E6%A8%A1%E5%9E%8B-0-f43f5e?style=flat-square" alt="零私有检测模型" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=flat-square" alt="MIT License" /></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/mascot-deck-dark.png" />
  <source media="(prefers-color-scheme: light)" srcset="assets/mascot-deck-light.png" />
  <img src="assets/mascot-deck-dark.png" width="100%" alt="Holmes 221B 六态福尔摩斯实时联动桌宠" />
</picture>

</div>

---

## 实机演示

**贝克街 221B 独立 Web 工作台**全流程实机录屏（零元数据 `FLUX.2` 局部改图案例，从上传到裁决与热力图比对）：

<div align="center">
  <img src="assets/live-demo-walkthrough.gif" width="96%" alt="Holmes 221B 实机端到端鉴真演示" />
</div>

<br/>

<table>
  <tr>
    <td width="50%" align="center">
      <a href="assets/live-workstation-home.jpg"><img src="assets/live-workstation-home.jpg" width="100%" alt="贝克街 221B 主界面" /></a>
      <sub><b>1. 贝克街 221B 工作台</b> — 6 个零元数据一键试测卷宗与待命桌宠。</sub>
    </td>
    <td width="50%" align="center">
      <a href="assets/live-telemetry-verdict.jpg"><img src="assets/live-telemetry-verdict.jpg" width="100%" alt="四轨正交遥测与裁决看板" /></a>
      <sub><b>2. 四轨正交遥测与裁决</b> — 实时分轨得分（<code>88% / 70.6% / 96.1% → 97%</code>）与右侧卷宗。</sub>
    </td>
  </tr>
  <tr>
    <td width="50%" align="center">
      <a href="assets/live-reasoning-chain.jpg"><img src="assets/live-reasoning-chain.jpg" width="100%" alt="完整视觉推理链" /></a>
      <sub><b>3. 透明推理链（CoT）</b> — 完整展示视觉思考链与工具调用轨迹，拒绝黑盒。</sub>
    </td>
    <td width="50%" align="center">
      <a href="assets/live-lightbox-compare.jpg"><img src="assets/live-lightbox-compare.jpg" width="100%" alt="原图与热力图全屏对比灯箱" /></a>
      <sub><b>4. 原图 vs 热力图全屏灯箱</b> — 支持 <code>1×–2.6×</code> 放大与 Effort W8A32 像素级并排核验。</sub>
    </td>
  </tr>
</table>

<details>
<summary><b>黑曜金暗色 ⇄ 羊皮纸浅色双主题 & 鉴真鉴定书导出实拍</b></summary>
<br/>
<table>
  <tr>
    <td width="50%" align="center">
      <a href="assets/live-evidence-report.jpg"><img src="assets/live-evidence-report.jpg" width="100%" alt="黑曜金暗色证物与鉴定书" /></a>
      <sub><b>黑曜金暗色模式</b> — 1:1 证物胶片条与一键导出可打印 HTML/PDF《鉴真鉴定书》。</sub>
    </td>
    <td width="50%" align="center">
      <a href="assets/live-light-theme.jpg"><img src="assets/live-light-theme.jpg" width="100%" alt="羊皮纸浅色主题" /></a>
      <sub><b>羊皮纸浅色模式</b> — 裁决卡、推理报告与案件卷宗一键无损切换。</sub>
    </td>
  </tr>
</table>
</details>

---

## 神经异常热力图

线上部署的纯 CPU `W8A32` ONNX 双编码器探针（`0.65 CLIP-L/336 + 0.35 DINOv2-L/392` Effort SVD-LoRA）在 4 类零元数据样本上的**无修原出热力图**——伪造图精准点亮金红异常区，真拍人像保持 `0.4%` 冰冷低响应：

<div align="center">
  <a href="assets/forensic-heatmap-showcase.jpg">
    <img src="assets/forensic-heatmap-showcase.jpg" width="100%" alt="实时纯 CPU W8A32 ONNX 神经异常热力图画廊" />
  </a>
</div>

---

## 研究动机与核心亮点

- **通用 VLM 存在亚像素盲区：** 元数据剥离后，纯大模型在 256px 换脸与局部改图上 `ROC-AUC` 仅 `0.74–0.79`。
- **开源监督检测器畏惧社媒退化：** `CommunityForensics-ViT`（CVPR'25）从原图 `0.804` 骤降至去元数据 `0.746`、`0.6×` 降采样 `0.666`。
- **单一黑盒概率难以采信：** 严肃鉴真必须提供定位热力图、1:1 证物切片与可复核推理链。

**核心方案 — 四条严格隔离的正交证据轨（零私有检测模型 · 运行时零 GPU）：**

- **Track-1 · 并行双视角 MLLM：** 全图直觉与 1:1 自然色局部切片并行推理，分歧时触发零工具盲审仲裁，全程绝不向 Prompt 注入物理/探针数值。
- **Track-2 · ~120ms 纯 CPU 物理引擎：** 无训练 2D 二面体去对称 `M − M_EE`（同步消除 JPEG `8×8` 与 WebP `4×4` 干扰）、Rayleigh `PLV-16`、`H4` 梳状峰、Bayer CFA 否决与 228 KB YuNet 换脸接缝检测。
- **Track-3 · Effort SVD-LoRA 纯 CPU ONNX（0.0s 额外耗时）：** 冻结主奇异方向、仅训练 `CLIP-L/336 + DINOv2-L/392` 秩-32 正交残差并无损导出 `W8A32` ONNX（`r ≥ 0.9996`），与 Track-1 并行执行并输出 Inferno 热力图（`weights/` 仅占 `39 MB`）。
- **Track-4 · 贝叶斯对数几率 MAP：** 零泄漏标定融合（`z = 0.78·z₃ₜ + 0.22·zₚ`），内置重压 `Q≤64`、WebP、模糊与降采样四重护栏。

---

## 系统架构

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/architecture-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/architecture-light.svg" />
  <img src="assets/architecture-dark.svg" width="100%" alt="Holmes 221B 四轨正交鉴真系统架构" />
</picture>
</div>

---

## 评测与开源横评

基于 **1,400 张分辨率 1:1 对齐、覆盖 30 类生成器**的 4 分层学术基准评测（`DF40`、`DeepFakeFace`、2025–2026 前沿文生图与 `FLUX.2`/`Qwen-Image-Edit` 局部改图）；`test400` 全程**一次通过密封盲测**，完整明细见 **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**。

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/benchmarks-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="assets/benchmarks-light.svg" />
  <img src="assets/benchmarks-dark.svg" width="100%" alt="Holmes 221B 开源横评与 7 视角抗退化鲁棒性" />
</picture>
</div>

### 与公开开源检测器横评（`ROC-AUC` ↑）

| 模型 / 系统 | 架构 / 来源 | 密封盲测 `test400` (`str`) | 密封盲测 `test400` (`raw`) | `dev1000` (`str`) | `JPEG Q55` | `WebP Q75` | `Blur σ=1.0` | `Scale 0.6×` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `dima806-Deepfake-ViT` | ViT-B/16 (`dima806`) | 0.4587 | 0.4638 | 0.4188 | 0.4042 | 0.4060 | 0.4196 | 0.4214 |
| `Organika-SDXL-Swin` | Swin-Base (`Organika`) | 0.5285 | 0.5945 | 0.5183 | 0.4974 | 0.5426 | 0.5262 | 0.5469 |
| `umm-maybe-AI` | Swin-Base (`umm-maybe`) | 0.5832 | 0.5618 | 0.6040 | 0.5750 | 0.5739 | 0.5608 | 0.5651 |
| `DeepFake-Det-v2-ViT` | ViT-B/16 (`prithivMLmods`) | 0.6148 | 0.6136 | 0.6299 | 0.6514 | 0.6291 | 0.6407 | 0.6271 |
| `Ateeqq-SigLIP` | SigLIP (`Ateeqq`) | 0.6874 | 0.6865 | 0.6802 | 0.6885 | 0.6978 | 0.6894 | 0.6922 |
| `CommunityForensics-ViT` | ViT-S/16 (CVPR'25, 270 万图) | 0.7459 | 0.8043 | 0.7278 | 0.6789 | 0.6755 | 0.7183 | 0.6660 |
| `Zero-Shot Qwen4-35B` | 同基座纯 MLLM | 0.7889 | — | 0.7447 | — | — | — | — |
| **`Holmes-VisualProbe`** | **Effort 双编码器纯 CPU ONNX** | **0.9318** | **0.9334** | **0.9401** | **0.9561** | **0.9404** | **0.9551** | **0.9446** |
| **`Holmes 221B`（四轨）** | **MLLM + 物理 + Effort ONNX** | **`0.9893`** | **`0.9894`** | **`0.9859`** | **`0.9791`** | **`0.9638`** | **`0.9847`** | **`0.9528`** |

<details>
<summary><b>展开 Holmes 221B 全 7 视角详细指标（Acc · Prec · FPR · F1 · EER · TPR@5% · 分层 AUC）</b></summary>
<br/>

| 评测集与对抗视角 | N | Acc@50 | Prec | FPR | F1 | **ROC-AUC** | **EER** | **TPR@5%** | 分层 AUC (`A / B / C / D`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`acad_test400` 盲测 (`stripped`)** | 400 | **94.50%** | **95.88%** | **4.00%** | **0.9442** | **`0.9893`** | **5.50%** | **94.50%** | `0.9528 / 0.9979 / 0.9972 / 1.0000` |
| **`acad_test400` 盲测 (`raw`)** | 400 | **94.75%** | **94.53%** | **5.50%** | **0.9476** | **`0.9894`** | **5.00%** | **95.00%** | `0.9751 / 0.9990 / 0.9936 / 0.9919` |
| **`acad_dev1000` (`stripped` Q78)** | 1,000 | **94.60%** | **95.51%** | **4.40%** | **0.9455** | **`0.9859`** | **4.60%** | **95.40%** | `0.9735 / 0.9985 / 0.9896 / 0.9823` |
| **`U7` 严格未见集 (`stripped`)** | 700 | **94.43%** | **95.34%** | **4.57%** | **0.9437** | **`0.9825`** | **5.14%** | **94.86%** | 严格不参与标定 |
| **压测：高斯模糊 `σ=1.0 + Q82`** | 300 | **94.00%** | 91.77% | 8.67% | **0.9416** | **`0.9847`** | **6.00%** | **90.67%** | `0.9887 / 0.9954 / 0.9896 / 0.9778` |
| **压测：重压 `JPEG Q55`** | 300 | **92.00%** | **94.37%** | **5.33%** | **0.9178** | **`0.9791`** | **7.33%** | **87.33%** | `0.9756 / 1.0000 / 0.9881 / 0.9544` |
| **压测：社媒 `WebP Q75`** | 300 | **88.33%** | **97.52%** | **2.00%** | **0.8708** | **`0.9638`** | **8.67%** | **85.33%** | `0.9875 / 0.9945 / 0.9847 / 0.8500` |
| **压测：降采样 `0.6× + Q82`** | 300 | **87.33%** | **94.44%** | **4.67%** | **0.8623** | **`0.9528`** | **11.33%** | **82.67%** | `0.9870 / 0.9743 / 0.9842 / 0.8267` |

</details>

---

## 快速启动

多阶段 `Dockerfile` 自动利用 `weights/` 中 `39 MB` 适配器重建无损 `W8A32` ONNX 探针，交付**零 PyTorch 纯 CPU** 镜像，兼容任意 OpenAI-Compatible VLM 接口：

```bash
git clone https://github.com/Tongshiyan/Holmes.git && cd Holmes
docker build -t holmes-221b .
docker run -d --name holmes-221b -p 8080:8080 \
  -e LLM_BASE_URL="https://api.openai.com/v1" \
  -e LLM_API_KEY="your_api_key" \
  -e LLM_MODEL="Qwen/Qwen3-VL" \
  holmes-221b
# `curl -fsS http://127.0.0.1:8080/readyz` 就绪后访问 http://127.0.0.1:8080
```

<details>
<summary><b>本地开发启动 & 离线纯 CPU 冒烟验证（无需 API Key）</b></summary>

```bash
(cd runtime && npm ci --omit=dev)
python3 -m venv .venv && source .venv/bin/activate && pip install -r runtime/requirements.txt

# 一次性构建无损 W8A32 ONNX 探针至 engine/assets/
pip install torch timm onnx onnxscript safetensors && python3 scripts/build_onnx_probe.py

# 离线纯 CPU 物理引擎 + Effort 视觉探针验证
python3 -c 'import json,sys; sys.path.insert(0,"engine"); import forensic_tools as ft, visual_probe as vp; p=json.loads(ft.analyze_optical_physics("platform/demos/case_04_flux2_local_edit.jpg")["text"]); v=vp.analyze_visual_probe("platform/demos/case_04_flux2_local_edit.jpg",use_daemon=False); print(p["regime"], v.get("probe_prob"), v.get("per_model_prob"))'

# 启动 Web 工作台
cp .env.example .env && set -a && source .env && set +a && sh platform/entrypoint.sh
```

</details>

---

## 贡献者与协议

| 贡献者 | 主页 / 联系方式 |
| :--- | :--- |
| **Tongshiyan** | [@Tongshiyan](https://github.com/Tongshiyan) |
| **ysusysuxux** | [@ysusysuxux](https://github.com/ysusysuxux) |
| **Jin Zhuo** | [@JinZHUO1230](https://github.com/JinZHUO1230) · `zhuojin1230@sjtu.edu.cn` |

基于 [MIT License](LICENSE) 开源，为 **Hackbridge × neXus AI 黑客松 2027「AI鉴真 · Deepfake 深度伪造对抗赛道」** 参赛作品。

<details>
<summary><b>BibTeX 引用</b></summary>

```bibtex
@misc{holmes221b2026,
  title  = {Holmes 221B: Four-Track Orthogonal Forensics with Codec-Invariant Physics, Effort SVD-LoRA Probes, and Parallel 2-View MLLM},
  author = {Tongshiyan and ysusysuxux and zhuojin1230},
  year   = {2026},
  url    = {https://github.com/Tongshiyan/Holmes}
}
```

</details>
