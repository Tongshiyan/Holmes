<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://capsule-render.vercel.app/api?type=waving&color=0:0d111a,50:1c2541,100:c6841c&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=f5d084&fontAlignY=40&desc=%E5%9B%9B%E8%BD%A8%E6%AD%A3%E4%BA%A4%E5%8F%AF%E8%A7%A3%E9%87%8A%20AI%20%E5%9B%BE%E5%83%8F%E4%B8%8E%20Deepfake%20%E9%89%B4%E7%9C%9F%E5%B7%A5%E4%BD%9C%E5%8F%B0&descSize=15&descColor=e2e8f0&descAlignY=66" />
  <source media="(prefers-color-scheme: light)" srcset="https://capsule-render.vercel.app/api?type=waving&color=0:182032,55:2c3b5e,100:d59b2d&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=fff6dc&fontAlignY=40&desc=%E5%9B%9B%E8%BD%A8%E6%AD%A3%E4%BA%A4%E5%8F%AF%E8%A7%A3%E9%87%8A%20AI%20%E5%9B%BE%E5%83%8F%E4%B8%8E%20Deepfake%20%E9%89%B4%E7%9C%9F%E5%B7%A5%E4%BD%9C%E5%8F%B0&descSize=15&descColor=f1f5f9&descAlignY=66" />
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d111a,50:1c2541,100:c6841c&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=f5d084&fontAlignY=40&desc=%E5%9B%9B%E8%BD%A8%E6%AD%A3%E4%BA%A4%E5%8F%AF%E8%A7%A3%E9%87%8A%20AI%20%E5%9B%BE%E5%83%8F%E4%B8%8E%20Deepfake%20%E9%89%B4%E7%9C%9F%E5%B7%A5%E4%BD%9C%E5%8F%B0&descSize=15&descColor=e2e8f0&descAlignY=66" width="100%" alt="Holmes 221B" />
</picture>

<p>
  <a href="README.md">English</a> &nbsp;|&nbsp; <b>简体中文</b>
</p>

<p>
  <a href="#研究动机">研究动机</a> &nbsp;·&nbsp;
  <a href="#核心亮点">核心亮点</a> &nbsp;·&nbsp;
  <a href="#系统架构">系统架构</a> &nbsp;·&nbsp;
  <a href="#评测与横评结果">评测与横评结果</a> &nbsp;·&nbsp;
  <a href="#快速启动">快速启动</a> &nbsp;·&nbsp;
  <a href="#贡献者">贡献者</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Hackbridge%20%C3%97%20neXus-2027-c6841c?style=flat-square" alt="Hackbridge x neXus 2027" />
  <img src="https://img.shields.io/badge/%E5%AF%86%E5%B0%81%E7%9B%B2%E6%B5%8B%20AUC-0.9894-10b981?style=flat-square" alt="密封盲测 AUC 0.9894" />
  <img src="https://img.shields.io/badge/%E5%B1%80%E9%83%A8%E6%94%B9%E5%9B%BE%20AUC-1.0000-a78bfa?style=flat-square" alt="局部改图 AUC 1.0000" />
  <img src="https://img.shields.io/badge/%E7%BA%AF%20CPU%20%E8%BF%90%E8%A1%8C%E6%97%B6-%E9%9B%B6%20GPU-0ea5e9?style=flat-square" alt="纯 CPU 运行时" />
  <img src="https://img.shields.io/badge/%E7%A7%81%E6%9C%89%E6%A3%80%E6%B5%8B%E6%A8%A1%E5%9E%8B-0-f43f5e?style=flat-square" alt="零私有检测模型" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python 3.11+" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-64748b?style=flat-square" alt="MIT License" /></a>
</p>

</div>

<div align="center">
<table>
  <tr>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-idle.png" width="108" alt="待命" /><br/><sub><b>IDLE</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-thinking.png" width="108" alt="推理" /><br/><sub><b>THINKING</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-tool.png" width="108" alt="取证" /><br/><sub><b>TOOL</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-fake.png" width="108" alt="伪造" /><br/><sub><b>FAKE</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-real.png" width="108" alt="真迹" /><br/><sub><b>REAL</b></sub></td>
    <td align="center"><img src="platform/brand-holmes/lib/assets/holmes-uncertain.png" width="108" alt="慎判" /><br/><sub><b>UNCERTAIN</b></sub></td>
  </tr>
</table>
<sub>独立贝克街 221B Web 工作台内置 6 态实时联动福尔摩斯二次元桌宠，随视觉推理、像素取证与裁决结果实时切换神态。</sub>
</div>

---

## 研究动机

真实传播场景下的 AI 图像与 Deepfake 鉴真存在三类互补痛点：

- **通用多模态大模型（VLM）存在亚像素与低清盲区。** VLM 擅长语义与常识推理，但对 256px 视频换脸、说话头重演和高拟真局部 AI 编辑力不从心——元数据剥离后，纯 VLM 基线 `ROC-AUC` 仅 **`0.7447`–`0.7889`**。
- **公开监督检测器面对社媒退化严重掉点。** 即使在数百万张图像上训练的开源检测器也极易受域偏移与二次编码冲击：在我们的 4 分层密封盲测集上，`CommunityForensics-ViT`（CVPR'25）从原图 `0.8043` 跌至去元数据 **`0.7459`**，在 `0.6×` 降采样下进一步跌至 **`0.6660`**，多款高下载开源模型仅在 `0.52`–`0.69` 区间。
- **黑盒分数缺乏可解释取证链。** 单一置信度无法区分真实棚拍人像与细微局部 P 图，难以满足严肃核验需求。

**核心思路：** Holmes 将**四条严格正交的证据轨道**解耦执行（视觉推理阶段绝不向 Prompt 注入物理/探针数值，彻底杜绝锚定偏见）：把任意 OpenAI-Compatible 通用 VLM、~120ms 纯 CPU 编解码正交物理引擎，以及基于 **ICML'25 Effort SVD-LoRA** 训练并无损导出为纯 CPU `W8A32` ONNX 的开源双编码器视觉探针，在后置通过贝叶斯对数几率 MAP 无偏融合。

---

## 核心亮点

- **四轨正交鉴真架构（零私有模型、运行时零 GPU）：**
  - **Track-1 · 并行双视角 MLLM 视觉取证：** 并行执行全图直觉与 1:1 自然色局部聚焦（`ForensicZoom` / `2×` Lanczos / 焦内细节），仅在双视角分歧时触发零工具对称盲审仲裁（`0.85·中位数 + 0.15·均值`），对低/中清边界人脸施加信任域有界深审（`|Δz| ≤ 0.80`）。
  - **Track-2 · ~120ms 无训练纯 CPU 物理引擎：** 融合 **7 视图 2D 二面体去对称奇 8 模态（`M − M_EE`）**（代数上同步湮灭 JPEG `8×8` DCT-II 与 WebP VP8 `4×4` 环路去块干扰）、**Rayleigh 精确 `PLV-16`**、跨尺度 **`H4` 奇次子谐波梳状峰**、多尺度 Bayer CFA 绿超额与 228 KB **YuNet Face X-Ray** 换脸接缝探测。
  - **Track-3 · 开源双编码器 Effort SVD-LoRA 纯 CPU 探针（`Holmes-VisualProbe`）：** 冻结 `CLIP-ViT-L/14@336` 与 `DINOv2-ViT-L/14@392` 的主奇异方向，仅在正交残差子空间（`r=32`）上基于零泄漏学术语料与在线多退化管道（`RAW`/`JPEG Q45–92`/`WebP`/`Blur`/`Scale`）微调；经无损 **`MatMulNBits W8A32`** 导出纯 CPU ONNX（与 FP32 相关性 `r ≥ 0.9996`），与 Track-1 并行线程执行实现 **0.0s 额外端到端耗时**，同步输出 **像素对齐 Inferno 神经异常热力图** 与峰值定位框；仓库 `weights/` 直接随附仅 **`39 MB`** 的 FP16 轻量适配器。
  - **Track-4 · 贝叶斯对数几率 MAP 融合：** 零数据泄漏标定融合，内置重压 `Q≤64`、WebP VP8、高斯模糊与降采样四重自适应护栏。
- **领先开源榜首 +24%–30% AUC：** 400 张密封盲测集达到 **`0.9893` / `0.9894` ROC-AUC**（`Acc 94.5%` / `94.8%`，`EER 5.0%`–`5.5%`，**局部 AI 编辑 `1.0000` 完美 AUC**），在重压 `JPEG Q55`、`WebP Q75`、`Blur σ=1.0` 与 `0.6×` 降采样四种未知对抗退化下全面保持 **`0.9528`–`0.9847` ROC-AUC**。
- **贝克街 221B 独立 Web 工作台：** 基于 `@deepseek-ai/dsh@0.2.2-alpha.3` 原生打造，支持黑曜金/羊皮纸双主题、6 态福尔摩斯桌宠、**原图 vs 神经异常热力图 / 1:1 切片对比滑块灯箱**、右侧卷宗看板、6 个一键试测零元数据案例与可打印 HTML/PDF《鉴真鉴定书》导出。

---

## 系统架构

```mermaid
flowchart LR
    IMG(["待测图像<br/>原图 / 去元数据 / Q55 / WebP / 模糊 / 0.6x"]) --> T0["Turn-0 隐式溯源 + Q_est + OCR<br/>(C2PA / 国标 GB 45438-2025 / 水印)"]

    subgraph T1 ["Track-1: 并行双视角 MLLM 视觉推理"]
        P1["Pass-1A 全局初勘 || Pass-1B 1:1 细节聚焦<br/>(2x Lanczos / ForensicZoom / 焦内切片)"]
        P2["Pass-2 零工具盲审仲裁 + Pass-3 边界深审"]
        P1 --> P2
    end

    subgraph T2 ["Track-2: ~120ms 纯 CPU 物理取证"]
        PH["2D 二面体 M-M_EE 奇8模态 + PLV-16 + H4 梳状峰<br/>Bayer CFA 否决 + YuNet Face X-Ray + nyq_md"]
    end

    subgraph T3 ["Track-3: Effort W8A32 纯 CPU ONNX (并行)"]
        VP["0.65 CLIP-L/336 + 0.35 DINOv2-L/392<br/>Effort SVD-LoRA -> 概率 + 伪造子类 + 热力图"]
    end

    subgraph T4 ["Track-4: 正交贝叶斯 MAP 融合"]
        MAP["四假设对数几率 MAP + 抗退化护栏<br/>z_final = 0.78 * z_3track + 0.22 * z_probe"]
    end

    T0 --> P1
    T0 --> PH
    T0 --> VP
    P2 --> MAP
    PH --> MAP
    VP --> MAP
    MAP --> OUT(["四分类裁决 + 四轨遥测 + 神经热力图 + 1:1 证物 + 鉴定书"])
```

---

## 评测与横评结果

端到端评测基于 1,400 张 1:1 分辨率对齐的 4 分层学术基准，覆盖 **30 类主流生成器与真实数据源**（`DF40`、`DeepFakeFace`、`OpenFake` 2025–2026 前沿文生图与 `FLUX.2`/`Qwen-Image-Edit` 指令局部改图）。所有 `stripped` 视图均做全元数据剥离 + 最大边 `1440px` + JPEG `Q78` 重压；`acad_test400` 全程严格 **一次通过密封盲测**（零重叠、零调参）。完整分层明细见 **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**。

### 1. 与知名开源 AIGC / Deepfake 检测模型横评（无阈值依赖 `ROC-AUC` ↑）

| 模型 / 系统 | 架构 / 开源来源 | 密封盲测 `test400` (`str`) | 密封盲测 `test400` (`raw`) | 主测 `dev1000` (`str`) | 压测 `JPEG Q55` | 压测 `WebP Q75` | 压测 `Blur σ=1.0` | 压测 `Scale 0.6×` |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `dima806-Deepfake-ViT` | ViT-B/16 (`dima806/deepfake_vs_real...`) | 0.4587 | 0.4638 | 0.4188 | 0.4042 | 0.4060 | 0.4196 | 0.4214 |
| `Organika-SDXL-Swin` | Swin-Base (`Organika/sdxl-detector`) | 0.5285 | 0.5945 | 0.5183 | 0.4974 | 0.5426 | 0.5262 | 0.5469 |
| `umm-maybe-AI` | Swin-Base (`umm-maybe/AI-image-detector`) | 0.5832 | 0.5618 | 0.6040 | 0.5750 | 0.5739 | 0.5608 | 0.5651 |
| `DeepFake-Det-v2-ViT` | ViT-B/16 (`prithivMLmods/Deep-Fake-Det-v2`) | 0.6148 | 0.6136 | 0.6299 | 0.6514 | 0.6291 | 0.6407 | 0.6271 |
| `Ateeqq-SigLIP` | SigLIP (`Ateeqq/ai-vs-human-image-detector`) | 0.6874 | 0.6865 | 0.6802 | 0.6885 | 0.6978 | 0.6894 | 0.6922 |
| `CommunityForensics-ViT` | ViT-S/16 (CVPR'25, 270 万图, `buildborderless`) | 0.7459 | 0.8043 | 0.7278 | 0.6789 | 0.6755 | 0.7183 | 0.6660 |
| `Zero-Shot Qwen4-35B` | 同基座纯 MLLM（无 Holmes 取证轨） | 0.7889 | — | 0.7447 | — | — | — | — |
| **`Holmes-VisualProbe`（独立探针）** | **Effort `CLIP-L/336 + DINOv2-L/392` 纯 CPU ONNX** | **0.9318** | **0.9334** | **0.9401** | **0.9561** | **0.9404** | **0.9551** | **0.9446** |
| **`Holmes 221B`（完整四轨正交）** | **MLLM + 纯 CPU 物理 + Effort ONNX** | **`0.9893`** | **`0.9894`** | **`0.9859`** | **`0.9791`** | **`0.9638`** | **`0.9847`** | **`0.9528`** |

### 2. Holmes 221B 全 7 视角详细指标

| 评测集与对抗攻击视角 | 样本数 | Acc@50 | Precision | FPR | F1 | **ROC-AUC** | **EER** | **TPR@FPR5%** | 分层 AUC (`A / B / C / D`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`acad_test400` 密封盲测 (`stripped`)** | 400 | **94.50%** | **95.88%** | **4.00%** | **0.9442** | **`0.9893`** | **5.50%** | **94.50%** | `0.9528 / 0.9979 / 0.9972 / 1.0000` |
| **`acad_test400` 密封盲测 (`raw` 原图)** | 400 | **94.75%** | **94.53%** | **5.50%** | **0.9476** | **`0.9894`** | **5.00%** | **95.00%** | `0.9751 / 0.9990 / 0.9936 / 0.9919` |
| **`acad_dev1000` 主测 (`stripped` Q78)** | 1,000 | **94.60%** | **95.51%** | **4.40%** | **0.9455** | **`0.9859`** | **4.60%** | **95.40%** | `0.9735 / 0.9985 / 0.9896 / 0.9823` |
| **`U7` 严格未见集 (`stripped`)** | 700 | **94.43%** | **95.34%** | **4.57%** | **0.9437** | **`0.9825`** | **5.14%** | **94.86%** | 严格不参与标定常数拟合 |
| **压测：高斯模糊 `σ=1.0 + Q82`** | 300 | **94.00%** | 91.77% | 8.67% | **0.9416** | **`0.9847`** | **6.00%** | **90.67%** | `0.9887 / 0.9954 / 0.9896 / 0.9778` |
| **压测：极端重压 `JPEG Q55`** | 300 | **92.00%** | **94.37%** | **5.33%** | **0.9178** | **`0.9791`** | **7.33%** | **87.33%** | `0.9756 / 1.0000 / 0.9881 / 0.9544` |
| **压测：社媒转码 `WebP Q75`** | 300 | **88.33%** | **97.52%** | **2.00%** | **0.8708** | **`0.9638`** | **8.67%** | **85.33%** | `0.9875 / 0.9945 / 0.9847 / 0.8500` |
| **压测：降采样 `0.6× + Q82`** | 300 | **87.33%** | **94.44%** | **4.67%** | **0.8623** | **`0.9528`** | **11.33%** | **82.67%** | `0.9870 / 0.9743 / 0.9842 / 0.8267` |

---

## 内置试测卷宗

`platform/demos/` 内置 6 张零元数据学术样本，打开 Web 工作台点击即可一键体验全流程四轨取证与神经异常热力图：

<div align="center">
<table>
  <tr>
    <td align="center"><img src="platform/demos/case_01_df40_faceswap.jpg" height="90" alt="DF40" /><br/><sub><b>DF40 换脸</b><br/>256px Q78</sub></td>
    <td align="center"><img src="platform/demos/case_02_insightface_512.jpg" height="90" alt="InsightFace" /><br/><sub><b>InsightFace</b><br/>512px 人像</sub></td>
    <td align="center"><img src="platform/demos/case_03_frontier_2026_aigc.jpg" height="90" alt="Seedream-5" /><br/><sub><b>Seedream-5</b><br/>2026 文生图</sub></td>
    <td align="center"><img src="platform/demos/case_04_flux2_local_edit.jpg" height="90" alt="FLUX.2 Edit" /><br/><sub><b>FLUX.2 局部改图</b><br/>指令编辑</sub></td>
    <td align="center"><img src="platform/demos/case_05_authentic_docci.jpg" height="90" alt="DOCCI 真迹" /><br/><sub><b>DOCCI 实拍</b><br/>反误杀验真</sub></td>
    <td align="center"><img src="platform/demos/case_06_authentic_portrait.jpg" height="90" alt="Wiki 真迹" /><br/><sub><b>Wiki 新闻人像</b><br/>反误杀验真</sub></td>
  </tr>
</table>
</div>

---

## 快速启动

### Docker 一键部署（多阶段纯 CPU 精简镜像，推荐）

`Dockerfile` 在 Stage 1 自动利用仓库 `weights/` 中仅 `39 MB` 的 Effort SVD-LoRA 轻量适配器重建无损 `W8A32` 纯 CPU ONNX 探针，Stage 2 交付**零 PyTorch、零 GPU 依赖**的生产运行时镜像：

```bash
git clone https://github.com/Tongshiyan/Holmes.git
cd Holmes

docker build -t holmes-221b .
docker run -d --name holmes-221b -p 8080:8080 \
  -e LLM_BASE_URL="https://api.openai.com/v1" \
  -e LLM_API_KEY="your_api_key" \
  -e LLM_MODEL="Qwen/Qwen3-VL" \
  holmes-221b

# 就绪后浏览器访问 http://127.0.0.1:8080
curl -fsS http://127.0.0.1:8080/readyz
```

兼容任意 OpenAI-Compatible 多模态接口（vLLM、SGLang、OpenRouter、OpenAI、DashScope 等），亦可在 Web 界面 `Settings → Models` 中热修改；附加 `-e HOLMES_ACCESS_CODE="passcode"` 即可启用访问口令门禁。

### 本地启动与离线纯 CPU 冒烟

```bash
# 1. 安装 Node (@deepseek-ai/dsh) 与轻量 Python 运行时
(cd runtime && npm ci --omit=dev)
python3 -m venv .venv && source .venv/bin/activate
pip install -r runtime/requirements.txt

# 2. （可选，一次性）从 weights/ 轻量适配器构建无损 W8A32 ONNX 探针至 engine/assets/
pip install torch timm onnx onnxscript safetensors
python3 scripts/build_onnx_probe.py

# 3. 离线运行纯 CPU 物理引擎 + Effort 视觉探针（无需 API Key）
python3 -c 'import json, sys; sys.path.insert(0, "engine"); import forensic_tools as ft, visual_probe as vp; p=json.loads(ft.analyze_optical_physics("platform/demos/case_04_flux2_local_edit.jpg")["text"]); v=vp.analyze_visual_probe("platform/demos/case_04_flux2_local_edit.jpg", use_daemon=False); print("Physics:", p["regime"], p["vae_rolloff_prob"], "| Effort Probe:", v.get("probe_prob"), v.get("per_model_prob"))'

# 4. 启动独立 Web 工作台
cp .env.example .env   # 填写 LLM_BASE_URL / LLM_API_KEY / LLM_MODEL
set -a && source .env && set +a
sh platform/entrypoint.sh
```

---

## 贡献者

| 贡献者 | 主页 / 联系方式 |
| :--- | :--- |
| **Tongshiyan** | [@Tongshiyan](https://github.com/Tongshiyan) |
| **ysusysuxux** | [@ysusysuxux](https://github.com/ysusysuxux) |
| **Jin Zhuo** | [@JinZHUO1230](https://github.com/JinZHUO1230) · `zhuojin1230@sjtu.edu.cn` |

---

## 引用与开源协议

本项目基于 [MIT License](LICENSE) 开源，为 **Hackbridge × neXus AI 黑客松 2027「AI鉴真 · Deepfake 深度伪造对抗赛道」** 参赛作品。

```bibtex
@misc{holmes221b2026,
  title  = {Holmes 221B: Four-Track Orthogonal Forensics with Codec-Invariant Physics, Effort SVD-LoRA Probes, and Parallel 2-View MLLM},
  author = {Tongshiyan and ysusysuxux and zhuojin1230},
  year   = {2026},
  url    = {https://github.com/Tongshiyan/Holmes}
}
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:0d111a,50:c6841c,100:0d111a&height=3&section=footer" width="100%" alt="" />
