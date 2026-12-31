<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://capsule-render.vercel.app/api?type=waving&color=0:0d111a,50:1c2541,100:c6841c&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=f5d084&fontAlignY=40&desc=%E9%9B%B6%E7%A7%81%E6%9C%89%E9%BB%91%E7%9B%92%E6%A8%A1%E5%9E%8B%E7%9A%84%E5%8F%AF%E8%A7%A3%E9%87%8A%20AI%20%E5%9B%BE%E5%83%8F%E4%B8%8E%20Deepfake%20%E9%89%B4%E7%9C%9F%E5%B7%A5%E4%BD%9C%E5%8F%B0&descSize=15&descColor=e2e8f0&descAlignY=66" />
  <source media="(prefers-color-scheme: light)" srcset="https://capsule-render.vercel.app/api?type=waving&color=0:182032,55:2c3b5e,100:d59b2d&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=fff6dc&fontAlignY=40&desc=%E9%9B%B6%E7%A7%81%E6%9C%89%E9%BB%91%E7%9B%92%E6%A8%A1%E5%9E%8B%E7%9A%84%E5%8F%AF%E8%A7%A3%E9%87%8A%20AI%20%E5%9B%BE%E5%83%8F%E4%B8%8E%20Deepfake%20%E9%89%B4%E7%9C%9F%E5%B7%A5%E4%BD%9C%E5%8F%B0&descSize=15&descColor=f1f5f9&descAlignY=66" />
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0d111a,50:1c2541,100:c6841c&height=175&section=header&text=HOLMES%20221B&fontSize=50&fontColor=f5d084&fontAlignY=40&desc=%E9%9B%B6%E7%A7%81%E6%9C%89%E9%BB%91%E7%9B%92%E6%A8%A1%E5%9E%8B%E7%9A%84%E5%8F%AF%E8%A7%A3%E9%87%8A%20AI%20%E5%9B%BE%E5%83%8F%E4%B8%8E%20Deepfake%20%E9%89%B4%E7%9C%9F%E5%B7%A5%E4%BD%9C%E5%8F%B0&descSize=15&descColor=e2e8f0&descAlignY=66" width="100%" alt="Holmes 221B" />
</picture>

<p>
  <a href="README.md">English</a> &nbsp;|&nbsp; <b>简体中文</b>
</p>

<p>
  <a href="#研究动机">研究动机</a> &nbsp;·&nbsp;
  <a href="#核心亮点">核心亮点</a> &nbsp;·&nbsp;
  <a href="#系统架构">系统架构</a> &nbsp;·&nbsp;
  <a href="#评测结果">评测结果</a> &nbsp;·&nbsp;
  <a href="#快速启动">快速启动</a> &nbsp;·&nbsp;
  <a href="#贡献者">贡献者</a>
</p>

<p>
  <img src="https://img.shields.io/badge/Hackbridge%20%C3%97%20neXus-2027-c6841c?style=flat-square" alt="Hackbridge x neXus 2027" />
  <img src="https://img.shields.io/badge/%E5%AF%86%E5%B0%81%E7%9B%B2%E6%B5%8B%20AUC-0.9845-10b981?style=flat-square" alt="密封盲测 AUC 0.9845" />
  <img src="https://img.shields.io/badge/%E7%BA%AF%20CPU%20%E7%89%A9%E7%90%86-~120ms-0ea5e9?style=flat-square" alt="纯 CPU 物理 120ms" />
  <img src="https://img.shields.io/badge/%E7%A7%81%E6%9C%89%E9%BB%91%E7%9B%92%E6%A3%80%E6%B5%8B%E5%99%A8-0-f43f5e?style=flat-square" alt="零私有黑盒检测器" />
  <img src="https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square" alt="Python 3.11+" />
  <img src="https://img.shields.io/badge/Node-24.18-339933?style=flat-square" alt="Node 24" />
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
<sub>独立贝克街 221B Web 工作台内置 6 态实时联动二次元福尔摩斯桌宠，随视觉推理、像素取证与裁决结果实时切换神态。</sub>
</div>

---

## 研究动机

真实传播环境下的 AI 图像与 Deepfake 鉴真面临两类互补瓶颈：

- **通用多模态大模型（VLM）看不见亚像素信号。** VLM 擅长语义理解与逻辑推理，但面对低清视频换脸、人脸重演与高拟真局部 AI 编辑时存在明显盲区——在剥离元数据并经 JPEG Q78 二压后，纯 VLM 基线 `ROC-AUC` 仅为 **`0.7447`**（DF40 人脸重演召回率低至 **`0%`**）。
- **有监督黑盒鉴伪模型容易过拟合且缺乏解释性。** 针对特定生成器训练的检测器往往依赖数据集捷径，只给出黑盒概率，一旦经过社媒清元数据、JPEG 重压（`Q55`）、WebP 转码（`VP8`）、高斯模糊或降采样便大幅掉点。

**核心思路：** 与其再训练一个脆弱的黑盒检测网络，不如将任意通用 OpenAI-Compatible VLM 与 **~120ms 纯 CPU 无训练、编解码正交的古典光学 / 傅里叶复相位 / 几何物理引擎**结合——在视觉推理阶段保持严格正交以杜绝数值锚定偏见，随后通过贝叶斯对数几率 MAP 完成无偏融合。

---

## 核心亮点

- **零私有/微调鉴伪模型：** 仅使用通用 OpenAI-Compatible VLM + 纯 CPU NumPy / OpenCV / RapidOCR 与 228 KB OpenCV YuNet；物理引擎全部归一化常数严格无监督冻结（零标签）。
- **编解码正交纯 CPU 物理引擎（`v33`，~120ms/图）：**
  - **7 视图 2D 二面体去对称奇 8 模态（`M − M_EE`）**：在代数上同步湮灭 JPEG `8×8` DCT-II 与 WebP VP8 `4×4` 环路去块的周期干扰，穿透社媒转码捕获 DiT/VAE 上采样残差。
  - **Rayleigh 精确 `PLV-16` 与 `H4` 跨尺度梳状峰**：度量与 JPEG `8×8` 及 Bayer `4×4` 严格正交的 `16×16` 奇数谐波复相位锁定，并结合 `(f16, 3f16)` 奇次子谐波峰抵御未知比例降采样。
  - **尺度-2 Bayer 绿超额、双通道光学无罪否决与 YuNet Face X-Ray**：有效区分真实相机拜耳光学特征与合成纹理，并零训练暴露低清换脸的椭圆融合接缝。
- **1,400 张零噪声学术基准实证（零过拟合）：** 1:1 分辨率对齐覆盖 30 类生成器（`DF40`、`DeepFakeFace`、`OpenFake` 2025–2026 文生图与 `FLUX.2`/`Qwen-Image-Edit` 局部编辑），在 400 张密封盲测集取得 **`0.9845` ROC-AUC**，严格未见 700 张达 **`0.9820` ROC-AUC**（相对纯 VLM 基线 **`+0.2348`**）。
- **可解释取证证据链与鉴定书导出：** 流式输出双眼/接缝/文字 1:1 高清切片（`ForensicZoom` / `TextPecker`）、原图 `[x1, y1, x2, y2]` 定位框、分轨遥测与控辩依据，支持一键导出可打印 HTML/PDF《福尔摩斯鉴真鉴定书》。
- **贝克街 221B 独立 Web 工作台：** 基于 `@deepseek-ai/dsh@0.2.2-alpha.3` 原生构建，提供黑曜金暗黑 / 羊皮纸浅色双主题、6 态桌宠、右侧「案件卷宗」及 6 个一键试测零元数据案例。

---

## 系统架构

```mermaid
flowchart LR
    IMG(["待测图像<br/>原图 / 去元数据 / Q55 / WebP / 模糊 / 0.6x"]) --> R{"分辨率与编码路由<br/>Turn-0 溯源 + Q_est"}

    subgraph T1 ["Track-1: 并行双视角 MLLM 视觉取证"]
        P1["Pass-1A 全局初勘 || Pass-1B 1:1 细节聚焦<br/>(2x Lanczos / ForensicZoom / 焦内切片)"]
        P2["Pass-2 零工具盲审仲裁<br/>(0.85*中位数 + 0.15*均值)"]
        P3["Pass-3 边界人脸有界深审<br/>(在 [40, 60] 施加 |Delta z| <= 0.80)"]
        P1 --> P2 --> P3
    end

    subgraph T2 ["Track-2: ~120ms 纯 CPU 无训练物理引擎"]
        L["低清 <= 280px: YuNet Face X-Ray + nyq_md + 双无罪否决"]
        M["中清 <= 550px: Core-4 + 面背拉普拉斯差 + y_minus_cd_l1 + es_d21"]
        H["高清 > 550px: Bayer CFA + 2D二面体 M-M_EE + PLV-16 + H4 梳状峰"]
    end

    subgraph T3 ["Track-3: 贝叶斯 MAP 融合与四重护栏"]
        MAP["四假设对数几率 MAP<br/>max(H1, H2, H3) + Tail(H4) + Bayer 否决"]
        G["四重护栏: Q<=64 | WebP VP8 | 模糊 es_d21 | 缩放 <180px"]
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
    G --> OUT(["四分类裁决 + 三轨遥测 + 1:1 证物切片 + 鉴定书"])
```

1. **Track-1（视觉推理）：** 并行执行全图直觉与 1:1 自然色细节聚焦，不向提示词注入原始物理数值（消除锚定偏见）；仅在双视角分歧时触发零工具对称盲审仲裁（`Pass-2`），并对低/中清争议人脸施加信任域有界深审（`Pass-3`）。
2. **Track-2（纯 CPU 物理）：** 按分辨率与编码头自动路由至经域捷径校验的古典光学与频谱相位通道（~120ms/图，无需 GPU）。
3. **Track-3（正交融合）：** 以四假设贝叶斯对数几率 MAP 融合双轨证据，并自动适配极端重压、WebP VP8 去块、高斯模糊与降采样退化。

---

## 评测结果

端到端覆盖四大伪造分层（30 类生成器/数据源），所有 `stripped` 视图均做全元数据剥离 + 最大边 `1440px` + JPEG `Q78` 重压。完整 `v0 → v33` 消融演进、分分层明细及已证伪特征记录见 **[docs/BENCHMARKS.md](docs/BENCHMARKS.md)**。

| 评测集与视角 | 版本 | Acc@50 | Precision | FPR | **ROC-AUC** | **EER** | **TPR@FPR5%** | 关键亮点 |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| `acad_dev1000` (`stripped` Q78) | `v0` 纯 VLM 基线 | 66.8% | 88.9% | 4.8% | `0.7447` | 34.8% | 38.4% | A 层 `0.513` · D 层 `0.587` |
| `acad_dev1000` (`stripped` Q78) | **`v28` Multi-Scale Apex** | **92.5%** | **93.6%** | **6.2%** | **`0.9795`** | **7.6%** | **90.2%** | 严格未见 700 张 **`0.9820`** (`+0.2348`) |
| `acad_test400` 密封盲测 (`stripped`) | **`v25 / v30` Apex** | **92.8%** | **94.8%** | **5.0%** | **`0.9845`** | **6.5%** | **90.5%** | `B = 0.9954`；Wiki 与 CelebDF **`0%` 误杀** |
| `acad_test400` 密封盲测 (`raw` 原图) | **`v28` Multi-Scale Apex** | **93.0%** | **93.4%** | **6.5%** | **`0.9778`** | **7.5%** | **90.0%** | `B = 0.9894`；局部编辑 `D` **`100%` 召回** |
| 压测：极端重压 `JPEG Q55` (`dev300`) | `v26 / v30` Dual-Veto | **88.7%** | 92.0% | 7.3% | **`0.9460`** | 12.0% | **82.0%** | `B = 0.9858` (`0%` 误杀)，`D = 0.8989` |
| 压测：社媒转码 `WebP Q75` (`dev300`) | `v25 / v31` Dihedral VP8 | **81.7%** | **96.0%** | **2.7%** | **`0.9190`** | 16.7% | **69.3%** | `v31` 2D 二面体推升 `A = 0.9240` |
| 压测：`Blur σ=1.0` / `Scale 0.6×` | `v25 / v27` 抗退化护栏 | 84.3% / 80.0% | 79.9% / 86.9% | 23.3% / 10.7% | **`0.9441` / `0.8615`** | 11.3% / 22.7% | 79.3% / 46.7% | 模糊 `B: 0.709→0.937`；缩放 `A: 0.925` |

<sub>仓库默认版本为 <code>v33</code>（<code>v28/v30</code> 洁净底座 + <code>v32</code> 7 视图 2D 二面体 <code>M − M_EE</code> + <code>v33</code> 压缩低清剪枝）。</sub>

---

## 内置试测卷宗

`platform/demos/` 内置 6 张零元数据学术样本，打开 Web 工作台点击即可一键运行全流程取证：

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

### Docker 一键部署（推荐）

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

兼容任意 OpenAI-Compatible 多模态接口（vLLM、SGLang、OpenRouter、OpenAI、DashScope 等），亦可在 Web 界面 `Settings → Models` 中随时热修改。如需演示访问口令保护，附加 `-e HOLMES_ACCESS_CODE="passcode"` 即可。

### 本地启动与离线纯 CPU 物理冒烟

```bash
# 安装 Node (@deepseek-ai/dsh) 与轻量 Python 依赖（无需 PyTorch 与 GPU）
(cd runtime && npm ci --omit=dev)
python3 -m venv .venv && source .venv/bin/activate
pip install -r runtime/requirements.txt

# 1. 离线运行 ~120ms 纯 CPU 物理引擎（零 API Key、零网络）
python3 -c 'import json, sys; sys.path.insert(0, "engine"); import forensic_tools as ft; r=json.loads(ft.analyze_optical_physics("platform/demos/case_04_flux2_local_edit.jpg")["text"]); print({k:r[k] for k in ("regime","physics_anomaly_prob","vae_rolloff_prob","plv16_prob")})'

# 2. 启动独立 Web 工作台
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
  title  = {Holmes 221B: Codec-Orthogonal Pure-CPU Physics and Parallel 2-View MLLM for Explainable Deepfake and AIGC Forensics},
  author = {Tongshiyan and ysusysuxux and zhuojin1230},
  year   = {2026},
  url    = {https://github.com/Tongshiyan/Holmes}
}
```

<img src="https://capsule-render.vercel.app/api?type=rect&color=0:0d111a,50:c6841c,100:0d111a&height=3&section=footer" width="100%" alt="" />
