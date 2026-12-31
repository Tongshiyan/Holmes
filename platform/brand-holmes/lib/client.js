window.__ModuleLoader__.load({
	id: "@holmes/dsh-client-ui-brand-holmes",
	factory: (require) => {
		var module = { exports: {} };
		var exports = module.exports;
		Object.defineProperty(exports, Symbol.toStringTag, { value: "Module" });
		const jsx = require("react/jsx-runtime");
		const React = require("react");
		const ReactDOM = require("react-dom");

		const APP_TITLE = "Holmes · 福尔摩斯 AI 鉴真实验室";
		const PKG_ASSET_PREFIX = "/plugins/@holmes/dsh-client-ui-brand-holmes/assets/";
		const FALLBACK_ASSET_PREFIX = "/__holmes/assets/";
		const CASEBOARD_ID = "holmes-caseboard";
		const CASEBOARD_KIND = "holmes-caseboard";

		const HOLMES_FAVICON_SVG = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><defs><linearGradient id="hg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#1d2740"/><stop offset="100%" stop-color="#0d111a"/></linearGradient><linearGradient id="hb" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="#f7d27c"/><stop offset="55%" stop-color="#e5a93c"/><stop offset="100%" stop-color="#b47517"/></linearGradient></defs><rect width="64" height="64" rx="16" fill="url(#hg)" stroke="url(#hb)" stroke-width="2.5"/><circle cx="28" cy="27" r="13" fill="rgba(56,189,248,0.14)" stroke="url(#hb)" stroke-width="3.5"/><path d="M38 37L49 48" stroke="url(#hb)" stroke-width="5" stroke-linecap="round"/><circle cx="24" cy="23" r="3" fill="#38bdf8" opacity="0.9"/><path d="M21 31c3 3 10 3 14 0" stroke="#f7d27c" stroke-width="1.6" stroke-linecap="round" fill="none"/></svg>`;

		const TOOL_LIVE_LABELS = {
			stage_evidence_intake: "Turn-0 隐式溯源、水印与纯 CPU 光学/VAE 物理分析...",
			turn0_prefill: "正在提取 C2PA / GB 45438-2025 与 SRM-KV / Haar / VAE 物理频谱...",
			stage_visual_forensics_loop: "Pass-1 并行三路取证（全局 MLLM ∥ 1:1 细节 ∥ Effort 双编码器探针）...",
			visual_probe: "Track-3 开源双编码器 Effort 视觉探针与神经异常热力图完成",
			stage_micro_forensics_pass2: "Pass-2 分歧/边界样本 1:1 显微工具独立仲裁中...",
			stage_borderline_pass3: "Pass-3 边界人脸深审（中等推理深度 · 对称控辩复核中）...",
			stage_blind_pass2: "盲审复核裁判独立去偏核验中...",
			detail_focus: "1:1 自然色人脸/SRM 局部细节自动聚焦切片",
			inspect_text_anomalies: "正在执行 TextPecker 文字笔画取证...",
			inspect_face_and_boundary: "YuNet 双瞳角膜高光与换脸接缝核验...",
			inspect_region: "正在执行 1:1 无损局部高清放大...",
			analyze_local_tamper_signals: "JPEG Ghost / BAG / NLF 局部篡改扫描...",
			read_panels: "正在分片精读多格拼图 / 长图细节...",
			holmes_reasoning: "贝克街 221B 四轨正交取证推理综合分析中...",
		};

		const TOOL_SHORT_NAMES = {
			visual_probe: "神经异常热力图 (Effort 探针)",
			detail_focus: "1:1 局部/人脸自动聚焦",
			inspect_text_anomalies: "TextPecker 文字笔画",
			inspect_face_and_boundary: "ForensicZoom 人脸/双瞳",
			inspect_region: "1:1 局部高清放大",
			analyze_local_tamper_signals: "JPEG/BAG/NLF 篡改扫描",
			read_panels: "多格高清分片",
			scan_watermarks_and_ocr: "四角水印 OCR",
			inspect_metadata_and_compression: "隐式溯源/压缩画像",
			input: "待检测原图",
		};

		const REGIME_LABELS = {
			low_res_video_or_crop: "低清视频/换脸模式 (≤280px)",
			mid_res_portrait: "中清人像/说话头模式 (≤550px)",
			high_res_photo: "高清全图/局部编辑模式 (>550px)",
		};

		const HYPOTHESIS_LABELS = {
			H1_FULL_AIGC: "MAP 优胜: H1 全图 AIGC",
			H2_LOCAL_VAE: "MAP 优胜: H2 2×2/4×4 VAE 空间相位",
			H3_DIT16_PLV: "MAP 优胜: H3 16×16 DiT 复相位锁定 (PLV-16)",
			H4_RESIZED_ODD16_COMB: "MAP 优胜: H4 跨尺度奇次 16×16 子谐波梳状峰",
			MID_PORTRAIT_HEAVY_JPEG_SHIELD: "🛡️ 抗重压门控保护 (Q≤64)",
			MID_PORTRAIT_BLUR_SHIELD: "🛡️ 抗高斯模糊自适应护栏 (es_d21)",
			MID_PORTRAIT_DUAL: "512px 人像双视角 + 物理正交融合",
			LOW_RES_GAN_DIFF: "低清纯 GAN 物理 + 2× Lanczos 说话头双视角",
			LOW_RES_NEURAL_AVATAR: "低清神经说话头 / 数字人双假设 MAP",
			PROVENANCE_HARD_PROOF: "隐式元数据硬溯源",
		};

		const HOLMES_QUOTES = [
			"「排除一切不可能，剩下的无论多么难以置信，必是真相。」— Baker Street 221B",
			"「缺失 EXIF 等于零证据；真正的伪造会留在像素笔画、瞳孔反光与物理光影里。」",
			"「皮肤光滑只是 Tier-C 软错觉；没有硬证据，绝不冤枉一张精修实拍。」",
			"「对镜自拍的反字不是 AI 乱码——翻正之后再下定论，才是侦探的严谨。」",
			"「全局噪点均匀不等于实拍；现代扩散模型加二次 JPEG 压缩，照样可以伪造平滑噪声。」",
			"「点击下方任意案件卡片，或拖入一张图片，让我用 1:1 像素放大镜为你揭晓真相。」",
			"“Data! Data! Data! I can't make bricks without clay — drop an image to inspect!”",
		];

		const MASCOT_STATES = [
			{ key: "idle", label: "待命", sprite: "holmes-idle.png", dot: "#e5a93c", badge: "221B 待命中" },
			{ key: "thinking", label: "推理", sprite: "holmes-thinking.png", dot: "#f59e0b", badge: "推理研判中..." },
			{ key: "tool_calling", label: "取证", sprite: "holmes-tool.png", dot: "#38bdf8", badge: "像素取证扫描..." },
			{ key: "verdict_fake", label: "伪造", sprite: "holmes-fake.png", dot: "#f43f5e", badge: "真凶现形 · FAKE" },
			{ key: "verdict_real", label: "真迹", sprite: "holmes-real.png", dot: "#10b981", badge: "真迹无误 · REAL" },
			{ key: "verdict_uncertain", label: "存疑", sprite: "holmes-uncertain.png", dot: "#fbbf24", badge: "退化存疑 · CHECK" },
		];

		const LOCALE_OVERRIDES = {
			conversation: {
				zh: {
					"hero.headline": "Holmes",
					"hero.preview": "221B",
					"placeholder.hero": "拖入或上传任意图片，让福尔摩斯拆解 AI 生成、换脸与局部 P 图痕迹...",
				},
				en: {
					"hero.headline": "Holmes",
					"hero.preview": "221B",
					"placeholder.hero": "Drop or paste any image to investigate AI generation, deepfakes & local edits...",
				},
			},
			"settings.models": {
				zh: {
					welcomeTitle: "欢迎来到 Holmes · 福尔摩斯 AI 鉴真实验室",
					welcomeBody:
						"Holmes（福尔摩斯）是独立的像素级 AI 图像与 Deepfake 深度伪造取证工作台。\n\n支持 Turn-0 隐式溯源（C2PA / 国标 GB 45438-2025）与显式水印检测、TextPecker 文字笔画取证、ForensicZoom 双瞳角膜高光与换脸接缝核验、1:1 局部高清放大与镜像翻正、JPEG Ghost/BAG/NLF 局部篡改扫描，以及控辩对抗自检与独立鉴真报告导出。",
					welcomeContinue: "进入 221B 实验室",
				},
				en: {
					welcomeTitle: "Welcome to Holmes 221B Forensics Lab",
					welcomeBody:
						"Holmes is a standalone pixel-level AI Image & Deepfake Forensics workstation featuring provenance inspection, TextPecker stroke forensics, ForensicZoom ocular & boundary verification, local tamper scanning, and prosecutor-defender calibration.",
					welcomeContinue: "Enter 221B Lab",
				},
			},
		};

		// ── Shared Event Bus & Reactive Forensics Store ──────────────────────────────
		function ensureHolmesRuntime() {
			if (!window.__HOLMES_BUS__) {
				const listeners = new Set();
				window.__HOLMES_BUS__ = {
					emit(type, detail) {
						const ev = { type, detail, ts: Date.now() };
						listeners.forEach((fn) => {
							try { fn(ev); } catch (_) {}
						});
					},
					subscribe(fn) {
						listeners.add(fn);
						return () => listeners.delete(fn);
					},
				};
			}
			if (!window.__HOLMES_STORE__) {
				const subs = new Set();
				const state = {
					reportsByRunId: {},
					reportsByCallId: {},
					sessionLatestRunId: {},
					order: [],
					activeRunId: null,
					lightbox: null, // { report, index }
					loadedRemote: false,
				};
				const notify = () => {
					subs.forEach((fn) => {
						try { fn(); } catch (_) {}
					});
				};
				window.__HOLMES_STORE__ = {
					getState: () => state,
					subscribe(fn) {
						subs.add(fn);
						return () => subs.delete(fn);
					},
					upsertReport(report, meta = {}) {
						if (!report || !report.run_id) return;
						const runId = String(report.run_id);
						const prev = state.reportsByRunId[runId];
						state.reportsByRunId[runId] = { ...prev, ...report, _sessionId: meta.sessionId || prev?._sessionId || null, _callId: meta.callId || prev?._callId || null };
						if (meta.callId) state.reportsByCallId[String(meta.callId)] = runId;
						if (meta.sessionId) state.sessionLatestRunId[String(meta.sessionId)] = runId;
						if (!state.order.includes(runId)) {
							state.order = [runId, ...state.order].slice(0, 30);
						}
						if (!state.activeRunId || meta.makeActive) state.activeRunId = runId;
						notify();
					},
					setActiveRunId(runId) {
						if (runId && state.reportsByRunId[runId]) {
							state.activeRunId = runId;
							notify();
						}
					},
					openLightbox(report, index = 0) {
						if (!report) return;
						state.lightbox = { report, index };
						notify();
					},
					closeLightbox() {
						if (state.lightbox) {
							state.lightbox = null;
							notify();
						}
					},
					hydrateFromServer() {
						if (state.loadedRemote) return;
						state.loadedRemote = true;
						fetch("/__holmes/latest-cases", { cache: "no-store" })
							.then((r) => (r.ok ? r.json() : null))
							.then((d) => {
								if (!d || !Array.isArray(d.cases)) return;
								let changed = false;
								for (const c of d.cases) {
									if (c && c.run_id && !state.reportsByRunId[c.run_id]) {
										state.reportsByRunId[c.run_id] = c;
										if (!state.order.includes(c.run_id)) state.order.push(c.run_id);
										changed = true;
									}
								}
								if (!state.activeRunId && state.order.length > 0) {
									state.activeRunId = state.order[0];
									changed = true;
								}
								if (changed) notify();
							})
							.catch(() => {});
					},
				};
			}
			return { bus: window.__HOLMES_BUS__, store: window.__HOLMES_STORE__ };
		}

		function useHolmesStore() {
			const { store } = ensureHolmesRuntime();
			const [, forceTick] = React.useReducer((x) => x + 1, 0);
			React.useEffect(() => store.subscribe(forceTick), [store]);
			return store;
		}

		// Module-level ref to ctx.sidebarRight so VerdictCard & TurnTail can open Caseboard directly
		let sidebarRightService = null;
		function openHolmesCaseboard(report) {
			const { store } = ensureHolmesRuntime();
			if (report && report.run_id) {
				store.upsertReport(report, { makeActive: true });
			}
			try {
				if (sidebarRightService) {
					if (typeof sidebarRightService.openTab === "function") {
						sidebarRightService.openTab(CASEBOARD_KIND);
					}
					if (typeof sidebarRightService.isExpanded === "function" && !sidebarRightService.isExpanded()) {
						sidebarRightService.toggleExpanded?.();
					}
					return true;
				}
			} catch (_) {}
			// Fallback: if sidebar right isn't ready, open Lightbox for immediate inspection
			if (report) store.openLightbox(report, 0);
			return false;
		}

		// ── Helper: Asset URL with graceful dual fallback ────────────────────────────
		function assetUrl(filename) {
			return PKG_ASSET_PREFIX + filename;
		}

		function handleMascotImgError(e, filename) {
			const img = e.currentTarget;
			if (!img.dataset.fallbackTried) {
				img.dataset.fallbackTried = "1";
				img.src = FALLBACK_ASSET_PREFIX + filename;
			} else {
				img.style.display = "none";
			}
		}

		// ── Helper: Parse embedded JSON report from tool output blocks ───────────────
		function parseHolmesReportFromContent(content) {
			if (!Array.isArray(content)) return null;
			for (const item of content) {
				if (!item || item.type !== "text" || typeof item.text !== "string") continue;
				const s = item.text;
				const startTag = "<!--HOLMES_REPORT_JSON_START-->";
				const endTag = "<!--HOLMES_REPORT_JSON_END-->";
				const i0 = s.indexOf(startTag);
				const i1 = s.indexOf(endTag);
				if (i0 >= 0 && i1 > i0) {
					try {
						return JSON.parse(s.slice(i0 + startTag.length, i1).trim());
					} catch (_) {}
				}
			}
			return null;
		}

		function verdictVisualMeta(verdict, fakeProb) {
			if (verdict === "FULL_AI_GENERATED") {
				return {
					tone: "fake",
					color: "#f43f5e",
					glow: "rgba(244, 63, 94, 0.32)",
					bg: "rgba(244, 63, 94, 0.13)",
					border: "rgba(244, 63, 94, 0.42)",
					label: "全图 AI 生成",
					en: "FULL AI GENERATED",
					stamp: "真凶现形 · FAKE",
					mascotState: "verdict_fake",
				};
			}
			if (verdict === "REAL_WITH_LOCAL_AI_EDIT") {
				return {
					tone: "local",
					color: "#f59e0b",
					glow: "rgba(245, 158, 11, 0.32)",
					bg: "rgba(245, 158, 11, 0.14)",
					border: "rgba(245, 158, 11, 0.44)",
					label: "局部 AI 伪造 / 编辑",
					en: "LOCAL AI FORGERY",
					stamp: "局部伪造 · TAMPERED",
					mascotState: "verdict_fake",
				};
			}
			if (verdict === "LIKELY_REAL") {
				return {
					tone: "real",
					color: "#10b981",
					glow: "rgba(16, 185, 129, 0.30)",
					bg: "rgba(16, 185, 129, 0.13)",
					border: "rgba(16, 185, 129, 0.42)",
					label: "大概率真实拍摄",
					en: "LIKELY AUTHENTIC",
					stamp: "真迹无误 · AUTHENTIC",
					mascotState: "verdict_real",
				};
			}
			return {
				tone: "uncertain",
				color: "#eab308",
				glow: "rgba(234, 179, 8, 0.28)",
				bg: "rgba(234, 179, 8, 0.13)",
				border: "rgba(234, 179, 8, 0.40)",
				label: "重度退化待定",
				en: "UNCERTAIN / DEGRADED",
				stamp: "证据受限 · UNCERTAIN",
				mascotState: "verdict_uncertain",
			};
		}

		function tierMeta(tier) {
			switch (tier) {
				case "A_HARD_PROOF":
					return { label: "Tier-A 硬证据", color: "#38bdf8", bg: "rgba(56, 189, 248, 0.14)", border: "rgba(56, 189, 248, 0.38)" };
				case "B_CORROBORATED_SIGNALS":
					return { label: "Tier-B 多维佐证", color: "#e5a93c", bg: "rgba(229, 169, 60, 0.14)", border: "rgba(229, 169, 60, 0.38)" };
				case "C_SOFT_STYLE_ONLY":
					return { label: "Tier-C 软风格线索", color: "#a78bfa", bg: "rgba(167, 139, 250, 0.14)", border: "rgba(167, 139, 250, 0.36)" };
				default:
					return { label: "无伪造异常证据", color: "#10b981", bg: "rgba(16, 185, 129, 0.12)", border: "rgba(16, 185, 129, 0.32)" };
			}
		}

		function escapeHtml(s) {
			return String(s ?? "")
				.replace(/&/g, "&amp;")
				.replace(/</g, "&lt;")
				.replace(/>/g, "&gt;")
				.replace(/"/g, "&quot;");
		}

		// ── Standalone Print-Ready HTML Dossier Exporter ─────────────────────────────
		async function fetchUrlAsDataUri(url) {
			if (!url) return "";
			try {
				const resp = await fetch(url);
				if (!resp.ok) return url;
				const blob = await resp.blob();
				return await new Promise((resolve) => {
					const reader = new FileReader();
					reader.onloadend = () => resolve(typeof reader.result === "string" ? reader.result : url);
					reader.onerror = () => resolve(url);
					reader.readAsDataURL(blob);
				});
			} catch (_) {
				return url;
			}
		}

		async function exportForensicDossierHtml(report) {
			if (!report) return;
			const vm = verdictVisualMeta(report.verdict, report.fake_prob);
			const tm = tierMeta(report.evidence_tier);
			const prob = Math.max(0, Math.min(100, Number(report.fake_prob ?? 50)));
			const radius = 58;
			const halfCirc = Math.PI * radius;
			const dashOffset = halfCirc * (1 - prob / 100);
			const angleRad = Math.PI * (1 - prob / 100);
			const nx = 80 + 48 * Math.cos(angleRad);
			const ny = 76 - 48 * Math.sin(angleRad);

			const origDataUri = await fetchUrlAsDataUri(report.image_url);
			const artifacts = Array.isArray(report.artifacts) ? report.artifacts : [];
			const embeddedArtifacts = await Promise.all(
				artifacts.slice(0, 8).map(async (art) => ({
					...art,
					dataUri: await fetchUrlAsDataUri(art.url),
				}))
			);

			const meta = report.prefill?.metadata || {};
			const cp = meta.compression_profile || {};
			const wm = report.prefill?.watermark || {};
			const optPhys = report.prefill?.optical_physics || {};
			const vlmP = report.vlm_fake_prob;
			const physP = report.physics_fake_prob ?? optPhys.physics_anomaly_prob;
			const vpObj = report.prefill?.visual_probe || {};
			const vpP = report.visual_probe_prob ?? vpObj.probe_prob;
			const vpPerModel = report.visual_probe_per_model ?? vpObj.per_model_prob;
			const vpSubCn = report.visual_probe_subtype_cn ?? vpObj.predicted_subtype_cn;
			const vpSubStr = vpPerModel && typeof vpPerModel === "object"
				? Object.entries(vpPerModel).map(([k, v]) => `${k} ${v}%`).join(" / ")
				: "";
			const optP = report.optical_coupling_prob ?? optPhys.optical_coupling_prob;
			const vaeP = report.vae_rolloff_prob ?? optPhys.vae_rolloff_prob;
			const plvP = report.plv16_prob ?? optPhys.plv16_prob;
			const pFlags = Array.isArray(report.physics_flags) && report.physics_flags.length ? report.physics_flags : (optPhys.physics_flags || []);
			const optMetrics = optPhys.metrics || {};
			const regimeKey = report.regime || optPhys.regime || "high_res_photo";
			const track2Sub =
				regimeKey === "high_res_photo"
					? (optP != null && vaeP != null ? ` (Bayer ${optP}% / Mirror-VAE ${vaeP}%${plvP != null ? ` / PLV16 ${plvP}%` : ""})` : "")
					: regimeKey === "low_res_video_or_crop"
						? (optP != null && vaeP != null ? ` (GAN/FaceXRay ${optP}% / Avatar ${vaeP}%${optMetrics.nyq_md != null ? ` / Nyq ${Number(optMetrics.nyq_md).toFixed(2)}` : ""})` : "")
						: `${optMetrics.es_d21 != null ? ` (锐边比 ${Number(optMetrics.es_d21).toFixed(2)}` : ""}${optMetrics.fb_lp_diff != null ? ` / 面背反差 ${Number(optMetrics.fb_lp_diff) >= 0 ? "+" : ""}${Number(optMetrics.fb_lp_diff).toFixed(2)}` : ""}${optMetrics.es_d21 != null ? ")" : ""}`;
			const guardBadges = [
				report.heavy_jpeg_gated ? "🛡️Q≤64抗重压盾" : "",
				report.webp_deblock_compensated ? "🛡️WebP VP8重校准" : "",
				report.winning_hypothesis === "MID_PORTRAIT_BLUR_SHIELD" ? "🛡️es_d21抗模糊盾" : "",
			].filter(Boolean).join(" · ");
			const regimeLabel = REGIME_LABELS[regimeKey] || "标准取证模式";
			const hypLabel = HYPOTHESIS_LABELS[report.winning_hypothesis] || "贝叶斯 MAP 双假设融合";
			const dateStr = new Date(report.timestamp || Date.now()).toLocaleString("zh-CN");

			const html = `<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>福尔摩斯鉴真鉴定书 · ${escapeHtml(report.run_id)}</title>
<style>
  :root { --bg:#0d111a; --card:#141b2a; --brass:#e5a93c; --cyan:#38bdf8; --ink:#f3efe6; --muted:#97a3b8; --border:rgba(229,169,60,.26); }
  * { box-sizing:border-box; }
  body { margin:0; padding:32px 20px; background:var(--bg); color:var(--ink); font-family:"PingFang SC","SF Pro Display",-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif; line-height:1.6; }
  .sheet { max-width:960px; margin:0 auto; background:var(--card); border:1px solid var(--border); border-radius:20px; overflow:hidden; box-shadow:0 24px 64px rgba(0,0,0,.45); }
  .banner { padding:26px 32px; background:linear-gradient(135deg,#192338 0%,#0f1523 65%,#1e1a14 100%); border-bottom:1px solid var(--border); display:flex; justify-content:space-between; align-items:center; gap:20px; flex-wrap:wrap; }
  .brand h1 { margin:0; font-size:24px; color:#f7d27c; letter-spacing:-.02em; }
  .brand p { margin:4px 0 0; font-size:12.5px; color:var(--muted); }
  .stamp { padding:8px 16px; border-radius:12px; font-weight:800; font-size:15px; border:1.5px solid ${vm.border}; background:${vm.bg}; color:${vm.color}; letter-spacing:.04em; }
  .body { padding:28px 32px; display:flex; flex-direction:column; gap:24px; }
  .top-grid { display:grid; grid-template-columns:230px 1fr; gap:24px; align-items:center; }
  .gauge-box { background:rgba(13,17,26,.7); border:1px solid rgba(255,255,255,.08); border-radius:16px; padding:16px; text-align:center; }
  .score { font-size:34px; font-weight:800; color:${vm.color}; margin-top:-6px; }
  .summary-box { background:rgba(13,17,26,.55); border:1px solid rgba(255,255,255,.08); border-radius:16px; padding:18px 20px; }
  .pills { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }
  .pill { font-size:12px; font-weight:600; padding:3px 10px; border-radius:999px; border:1px solid rgba(255,255,255,.14); color:var(--ink); background:rgba(255,255,255,.05); }
  .sec-title { margin:0 0 12px; font-size:14px; font-weight:700; color:#f7d27c; letter-spacing:.04em; text-transform:uppercase; display:flex; align-items:center; gap:8px; }
  .debate { display:grid; grid-template-columns:1fr 1fr; gap:14px; }
  .debate-col { border-radius:14px; padding:14px 16px; background:rgba(13,17,26,.58); border:1px solid rgba(255,255,255,.08); }
  .debate-col.pros { border-color:rgba(244,63,94,.32); }
  .debate-col.def { border-color:rgba(16,185,129,.32); }
  .debate-col h4 { margin:0 0 8px; font-size:13px; }
  .debate-col ul { margin:0; padding-left:18px; font-size:13px; color:#d7deeb; }
  .evidence-list { margin:0; padding-left:20px; color:#e5eaf3; font-size:13.5px; }
  .gallery { display:grid; grid-template-columns:repeat(auto-fill,minmax(240px,1fr)); gap:14px; }
  .shot { background:rgba(13,17,26,.7); border:1px solid rgba(255,255,255,.1); border-radius:12px; overflow:hidden; }
  .shot img { width:100%; height:190px; object-fit:contain; background:#070a10; display:block; }
  .shot .cap { padding:8px 10px; font-size:11.5px; color:var(--muted); border-top:1px solid rgba(255,255,255,.06); }
  .meta-grid { display:grid; grid-template-columns:repeat(4,1fr); gap:10px; }
  .meta-cell { background:rgba(13,17,26,.58); border:1px solid rgba(255,255,255,.08); border-radius:10px; padding:10px 12px; }
  .meta-cell .k { font-size:11px; color:var(--muted); }
  .meta-cell .v { font-size:13px; font-weight:650; color:var(--ink); margin-top:2px; word-break:break-all; }
  .footer { padding:16px 32px; border-top:1px solid var(--border); font-size:11.5px; color:var(--muted); display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px; }
  @media print { body { background:#fff; color:#111; padding:0; } .sheet { box-shadow:none; border:1px solid #ccc; } }
  @media (max-width:720px) { .top-grid,.debate,.meta-grid { grid-template-columns:1fr; } }
</style>
</head>
<body>
<div class="sheet">
  <div class="banner">
    <div class="brand">
      <h1>Holmes · 福尔摩斯 221B AI 鉴真鉴定书</h1>
      <p>案件编号：${escapeHtml(report.run_id)} · 签发时间：${escapeHtml(dateStr)} · 样本：${escapeHtml(report.image_name || "待检图像")}</p>
    </div>
    <div class="stamp">${escapeHtml(vm.stamp)}</div>
  </div>
  <div class="body">
    <div class="top-grid">
      <div class="gauge-box">
        <svg viewBox="0 0 160 92" width="180" height="104">
          <path d="M 22 76 A 58 58 0 0 1 138 76" fill="none" stroke="rgba(255,255,255,0.12)" stroke-width="11" stroke-linecap="round"/>
          <path d="M 22 76 A 58 58 0 0 1 138 76" fill="none" stroke="${vm.color}" stroke-width="11" stroke-linecap="round" stroke-dasharray="${halfCirc.toFixed(1)}" stroke-dashoffset="${dashOffset.toFixed(1)}"/>
          <line x1="80" y1="76" x2="${nx.toFixed(1)}" y2="${ny.toFixed(1)}" stroke="#f7d27c" stroke-width="2.5" stroke-linecap="round"/>
          <circle cx="80" cy="76" r="4.5" fill="#f7d27c"/>
        </svg>
        <div class="score">${prob}%</div>
        <div style="font-size:12px;color:#97a3b8;">AI 伪造概率 · ${escapeHtml(vm.label)}</div>
      </div>
      <div class="summary-box">
        <div class="pills">
          <span class="pill" style="border-color:${tm.border};color:${tm.color};background:${tm.bg}">${escapeHtml(tm.label)}</span>
          <span class="pill">四分类：${escapeHtml(report.verdict)}</span>
          <span class="pill">伪造类型：${escapeHtml(report.forgery_type || "none")}</span>
          <span class="pill">取证耗时：${escapeHtml(report.elapsed_sec ?? "-")}s</span>
        </div>
        <p style="margin:0;font-size:15px;font-weight:600;color:#fff;">${escapeHtml(report.summary || "已完成综合取证分析。")}</p>
        ${report.calibration_note ? `<p style="margin:8px 0 0;font-size:12px;color:#e5a93c;">校准说明：${escapeHtml(report.calibration_note)}</p>` : ""}
      </div>
    </div>

    <div>
      <h3 class="sec-title">一、四轨正交取证遥测与 Turn-0 物理画像（Holmes v35 · 零私有重型模型）</h3>
      <div class="meta-grid">
        <div class="meta-cell"><div class="k">Track-1 MLLM 双视角 + 边界深审</div><div class="v">${vlmP != null ? `${escapeHtml(vlmP)}%${report.p1a_holistic_prob != null && report.p1b_detail_prob != null ? ` (全局${report.p1a_holistic_prob}% ∥ 细节${report.p1b_detail_prob}%)` : ""}${report.p3_borderline_triggered && report.p3_borderline_prob != null ? ` · 边界深审 P3 ${report.p3_borderline_prob}%` : (report.p1a_effort === "medium" ? " · 深度人像推理" : "")}` : "-"}</div></div>
        <div class="meta-cell"><div class="k">Track-2 纯CPU光学/2D二面体/PLV物理</div><div class="v">${physP != null ? `${escapeHtml(physP)}%${escapeHtml(track2Sub)}${guardBadges ? ` · ${escapeHtml(guardBadges)}` : ""}` : "-"}</div></div>
        <div class="meta-cell"><div class="k">Track-3 开源双编码器 Effort 视觉探针</div><div class="v">${vpP != null ? `${escapeHtml(vpP)}%${vpSubCn ? ` [${escapeHtml(vpSubCn)}]` : ""}${vpSubStr ? ` (${escapeHtml(vpSubStr)})` : ""}` : "-"}</div></div>
        <div class="meta-cell"><div class="k">分域假设 / 隐式溯源 / JPEG 质量</div><div class="v">${escapeHtml(regimeLabel)} · ${escapeHtml(meta.provenance_status || "STRIPPED_NEUTRAL")} · Q${escapeHtml(cp.q_est ?? "?")}</div></div>
      </div>
      ${pFlags.length ? `<div style="margin-top:10px;display:flex;flex-wrap:wrap;gap:6px;">${pFlags.map((fl) => `<span class="pill" style="border-color:rgba(56,189,248,.4);color:#7dd3fc;background:rgba(56,189,248,.1);">${escapeHtml(fl)}</span>`).join("")}</div>` : ""}
    </div>

    <div>
      <h3 class="sec-title">二、幸存客观像素取证依据</h3>
      <ul class="evidence-list">
        ${(report.key_evidence || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("") || "<li>无额外补充条目</li>"}
      </ul>
    </div>

    <div>
      <h3 class="sec-title">三、Inline 控辩对抗自检记录（Prosecutor vs Defender）</h3>
      <div class="debate">
        <div class="debate-col pros">
          <h4 style="color:#fb7185;">控方指控（疑似伪造破绽）</h4>
          <ul>${(report.prosecutor_claims || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("") || "<li>控方未发现显著伪造破绽</li>"}</ul>
        </div>
        <div class="debate-col def">
          <h4 style="color:#34d399;">辩方反驳（实拍 / 美颜 / 压缩 / 镜面解释）</h4>
          <ul>${(report.defender_rebuttal || []).map((x) => `<li>${escapeHtml(x)}</li>`).join("") || "<li>无适用反驳理由</li>"}</ul>
        </div>
      </div>
    </div>

    <div>
      <h3 class="sec-title">四、原图与 1:1 高清证物切片档案</h3>
      <div class="gallery">
        ${origDataUri ? `<div class="shot"><img src="${origDataUri}" alt="original"/><div class="cap"><strong>待检测原图</strong> · ${escapeHtml(report.image_name || "")}</div></div>` : ""}
        ${embeddedArtifacts
					.map(
						(a) =>
							`<div class="shot"><img src="${a.dataUri}" alt="${escapeHtml(a.file)}"/><div class="cap"><strong>${escapeHtml(TOOL_SHORT_NAMES[a.tool] || a.tool || "证物")}</strong> · ${escapeHtml(a.hint || a.file)}</div></div>`
					)
					.join("")}
      </div>
    </div>
  </div>
  <div class="footer">
    <span>Holmes 221B Standalone AI Image &amp; Deepfake Forensics Lab</span>
    <span>使用浏览器「打印 → 另存为 PDF」即可输出正式 PDF 鉴定书</span>
  </div>
</div>
</body>
</html>`;

			const blob = new Blob([html], { type: "text/html;charset=utf-8" });
			const dlUrl = URL.createObjectURL(blob);
			const a = document.createElement("a");
			a.href = dlUrl;
			a.download = `holmes-forensic-report-${report.run_id || Date.now()}.html`;
			document.body.appendChild(a);
			a.click();
			a.remove();
			setTimeout(() => URL.revokeObjectURL(dlUrl), 1500);
		}

		// ── Victorian-Cyber Baker Street 221B Stylesheet ─────────────────────────────
		const HOLMES_CSS = `
/* ── Light Archival Parchment Theme ──────────────────────────────────────── */
:root, html, body, body[data-theme="light"], body[data-color-scheme="light"] {
	--dsw-static-deepseek-50: #fdf8eb !important;
	--dsw-static-deepseek-100: #faefd4 !important;
	--dsw-static-deepseek-200: #f2dca4 !important;
	--dsw-static-deepseek-300: #e7c26c !important;
	--dsw-static-deepseek-400: #d59b2d !important;
	--dsw-static-deepseek-450: #c2861e !important;
	--dsw-static-deepseek-500: #a86f13 !important;
	--dsw-static-deepseek-600: #8c590c !important;
	--dsw-static-deepseek-800: #462c06 !important;
	--dsw-static-deepseek-900: #2b1b04 !important;
	--dsw-alias-brand-primary-new-colorprimary-new-color: #b47817 !important;
	--dsw-alias-link: #9e650e !important;
	--dsw-alias-state-business-primary: #b47817 !important;
	--dsw-alias-state-business-tertiary: #f7ebd0 !important;
	--dsw-alias-label-primary-bluish: #935d0c !important;
	--dsw-alias-button-info-fill: #b47817 !important;
	--dsw-alias-button-info-hover: #96610f !important;
	--dsw-specific-bubble: #faf3e1 !important;
	--dsw-specific-bubble-highlight: #f2dca4 !important;
	--dsw-specific-sidebar-nav-item-active-accent: #f4e6c4 !important;
	--dsw-alias-bg-document-selection: rgba(229, 169, 60, 0.24) !important;
	--dsw-focus-ring-color: rgba(180, 120, 23, 0.30) !important;
	--holmes-canvas: #fbf8f1;
	--holmes-surface: #ffffff;
	--holmes-surface-2: #f6f0e2;
	--holmes-surface-hover: #fdf6e6;
	--holmes-border: rgba(120, 88, 32, 0.16);
	--holmes-border-strong: rgba(180, 120, 23, 0.42);
	--holmes-brass: #935f0d;
	--holmes-brass-bright: #b47817;
	--holmes-cyan: #0284c7;
	--holmes-ink: #1a1f2e;
	--holmes-ink-soft: #4e5668;
	--holmes-ink-muted: #5a6273;
	--holmes-shadow: 0 6px 20px -6px rgba(32, 24, 12, 0.08), 0 1px 3px rgba(32, 24, 12, 0.05);
	--holmes-shadow-hover: 0 14px 32px -10px rgba(180, 120, 23, 0.24), 0 3px 10px rgba(32, 24, 12, 0.06);
}

/* ── Dark Baker Street Noir Theme ────────────────────────────────────────── */
html.dark, body.dark, [data-theme="dark"], [data-theme="dark"] body, body[data-theme="dark"], [data-color-scheme="dark"], [data-color-scheme="dark"] body, body[data-color-scheme="dark"] {
	--dsw-static-deepseek-50: #1e1910 !important;
	--dsw-static-deepseek-100: #2d2312 !important;
	--dsw-static-deepseek-200: #493617 !important;
	--dsw-static-deepseek-300: #78581f !important;
	--dsw-static-deepseek-400: #e5a93c !important;
	--dsw-static-deepseek-450: #f0bc56 !important;
	--dsw-static-deepseek-500: #e5a93c !important;
	--dsw-static-deepseek-600: #c78b21 !important;
	--dsw-static-deepseek-800: #3d2c11 !important;
	--dsw-static-deepseek-900: #261b0a !important;
	--dsw-alias-bg-canvas: #0d111a !important;
	--dsw-alias-bg-surface: #141b2a !important;
	--dsw-alias-link: #f2c060 !important;
	--dsw-alias-state-business-primary: #e5a93c !important;
	--dsw-alias-state-business-tertiary: rgba(229, 169, 60, 0.16) !important;
	--dsw-alias-label-primary-bluish: #f5cd7a !important;
	--dsw-alias-button-info-fill: #d89b2b !important;
	--dsw-alias-button-info-hover: #e5a93c !important;
	--dsw-specific-bubble: rgba(229, 169, 60, 0.12) !important;
	--dsw-specific-bubble-highlight: rgba(229, 169, 60, 0.24) !important;
	--dsw-specific-sidebar-nav-item-active-accent: rgba(229, 169, 60, 0.16) !important;
	--holmes-canvas: #0d111a;
	--holmes-surface: #141b2a;
	--holmes-surface-2: #1a2437;
	--holmes-surface-hover: #1d283f;
	--holmes-border: rgba(229, 169, 60, 0.20);
	--holmes-border-strong: rgba(229, 169, 60, 0.48);
	--holmes-brass: #e5a93c;
	--holmes-brass-bright: #f7d27c;
	--holmes-cyan: #38bdf8;
	--holmes-ink: #f3efe6;
	--holmes-ink-soft: #b6c0d2;
	--holmes-ink-muted: #7f8ca4;
	--holmes-shadow: 0 10px 28px -8px rgba(0, 0, 0, 0.48);
	--holmes-shadow-hover: 0 16px 36px -8px rgba(229, 169, 60, 0.24), 0 4px 12px rgba(0, 0, 0, 0.4);
}

/* ── Atmospheric Baker Street Hero Backdrop ──────────────────────────────── */
[data-conversation-content]:has(.pXSMma_root),
[data-conversation-content]:has(.holmes-medallion-hero) {
	background-image:
		radial-gradient(ellipse 68% 45% at 50% 8%, rgba(229, 169, 60, 0.12) 0%, rgba(56, 189, 248, 0.05) 45%, transparent 74%),
		radial-gradient(circle at 1px 1px, rgba(160, 120, 40, 0.07) 1px, transparent 0);
	background-size: 100% 100%, 24px 24px;
}
html.dark [data-conversation-content]:has(.pXSMma_root),
body.dark [data-conversation-content]:has(.pXSMma_root),
[data-theme="dark"] [data-conversation-content]:has(.pXSMma_root),
[data-color-scheme="dark"] [data-conversation-content]:has(.pXSMma_root),
html.dark [data-conversation-content]:has(.holmes-medallion-hero),
body.dark [data-conversation-content]:has(.holmes-medallion-hero),
[data-theme="dark"] [data-conversation-content]:has(.holmes-medallion-hero),
[data-color-scheme="dark"] [data-conversation-content]:has(.holmes-medallion-hero) {
	background-image:
		radial-gradient(ellipse 72% 48% at 50% 6%, rgba(229, 169, 60, 0.16) 0%, rgba(56, 189, 248, 0.08) 44%, transparent 75%),
		radial-gradient(circle at 1px 1px, rgba(229, 169, 60, 0.06) 1px, transparent 0);
	background-size: 100% 100%, 24px 24px;
}

/* ── Keyframes ───────────────────────────────────────────────────────────── */
@keyframes holmesFloat {
	0%, 100% { transform: translateY(0px) rotate(0deg); }
	50% { transform: translateY(-5px) rotate(0.6deg); }
}
@keyframes holmesBreathe {
	0%, 100% { transform: scale(1) translateY(0px); }
	50% { transform: scale(1.018) translateY(-3px); }
}
@keyframes holmesSpinSlow {
	from { transform: rotate(0deg); }
	to { transform: rotate(360deg); }
}
@keyframes holmesSpinReverse {
	from { transform: rotate(360deg); }
	to { transform: rotate(0deg); }
}
@keyframes holmesScanline {
	0% { transform: translateY(-100%); opacity: 0; }
	15% { opacity: 0.9; }
	85% { opacity: 0.9; }
	100% { transform: translateY(115%); opacity: 0; }
}
@keyframes holmesStampPop {
	0% { transform: scale(1.6) rotate(-14deg); opacity: 0; }
	60% { transform: scale(0.95) rotate(-5deg); opacity: 1; }
	100% { transform: scale(1) rotate(-6deg); opacity: 1; }
}
@keyframes holmesImpactShake {
	0%, 100% { transform: translateX(0); }
	20% { transform: translateX(-4px) rotate(-1deg); }
	40% { transform: translateX(4px) rotate(1deg); }
	60% { transform: translateX(-2px); }
	80% { transform: translateX(2px); }
}
@keyframes holmesPulseGlow {
	0%, 100% { opacity: 0.55; transform: scale(1); }
	50% { opacity: 1; transform: scale(1.06); }
}
@keyframes holmesDustDrift {
	0%, 100% { transform: translate(0, 0); opacity: 0.35; }
	50% { transform: translate(4px, -10px); opacity: 0.95; }
}

/* ── Sidebar & Hero Brand Lockup ─────────────────────────────────────────── */
.holmes-medallion {
	position: relative;
	display: inline-flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
	border-radius: 50%;
	overflow: hidden;
	background: radial-gradient(circle at 35% 30%, #24304b, #0d111a);
	border: 1.5px solid var(--holmes-brass);
	box-shadow: 0 2px 10px rgba(229, 169, 60, 0.30), inset 0 1px 0 rgba(255, 255, 255, 0.25);
}
.holmes-medallion img {
	width: 100%;
	height: 100%;
	object-fit: cover;
	display: block;
}
.holmes-medallion-hero {
	border-width: 2px;
	box-shadow: 0 12px 32px -4px rgba(229, 169, 60, 0.42), 0 0 0 4px rgba(229, 169, 60, 0.14);
	transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
}
.holmes-medallion-hero:hover {
	transform: translateY(-2px) scale(1.05);
}

.holmes-sidebar-lockup {
	display: inline-flex;
	align-items: center;
	gap: 7px;
	line-height: 1;
}
.holmes-sidebar-name {
	font-family: "SF Pro Display", "Georgia", "PingFang SC", serif;
	font-weight: 800;
	font-size: 16px;
	letter-spacing: -0.02em;
	color: var(--holmes-ink);
}
.holmes-sidebar-pill {
	font-size: 10px;
	font-weight: 700;
	line-height: 1;
	padding: 3px 6px;
	border-radius: 999px;
	color: var(--holmes-brass-bright);
	background: rgba(229, 169, 60, 0.14);
	border: 0.5px solid var(--holmes-border-strong);
	letter-spacing: 0.04em;
}

.pXSMma_root,
[data-conversation-content] [class*="_root"]:has(.holmes-medallion-hero) { margin-bottom: 12px !important; }
.pXSMma_headline,
[class*="_headline"]:has(.holmes-medallion-hero) { gap: 14px !important; align-items: center !important; }
.pXSMma_titleGroup,
[class*="_headline"]:has(.holmes-medallion-hero) [class*="_titleGroup"] { align-items: baseline !important; gap: 10px !important; }
.pXSMma_titleGroup > span:first-child,
[class*="_headline"]:has(.holmes-medallion-hero) [class*="_titleGroup"] > span:first-child {
	font-family: "SF Pro Display", "Georgia", "PingFang SC", serif !important;
	font-size: 36px !important;
	font-weight: 800 !important;
	letter-spacing: -0.03em !important;
	background: linear-gradient(125deg, #2b1d08 0%, #8c590c 52%, #d49424 100%);
	-webkit-background-clip: text;
	background-clip: text;
	-webkit-text-fill-color: transparent;
}
html.dark .pXSMma_titleGroup > span:first-child,
body.dark .pXSMma_titleGroup > span:first-child,
[data-theme="dark"] .pXSMma_titleGroup > span:first-child,
[data-color-scheme="dark"] .pXSMma_titleGroup > span:first-child,
html.dark [class*="_headline"]:has(.holmes-medallion-hero) [class*="_titleGroup"] > span:first-child,
body.dark [class*="_headline"]:has(.holmes-medallion-hero) [class*="_titleGroup"] > span:first-child,
[data-theme="dark"] [class*="_headline"]:has(.holmes-medallion-hero) [class*="_titleGroup"] > span:first-child,
[data-color-scheme="dark"] [class*="_headline"]:has(.holmes-medallion-hero) [class*="_titleGroup"] > span:first-child {
	background: linear-gradient(125deg, #fff9ea 0%, #f7d27c 54%, #38bdf8 100%);
	-webkit-background-clip: text;
	background-clip: text;
	-webkit-text-fill-color: transparent;
}
.pXSMma_previewBadge,
[class*="_headline"]:has(.holmes-medallion-hero) [class*="_previewBadge"] {
	border: 0.5px solid var(--holmes-border-strong) !important;
	border-radius: 999px !important;
	padding: 3px 9px !important;
	font-size: 11px !important;
	font-weight: 700 !important;
	color: var(--holmes-brass) !important;
}

.holmes-hero-meta {
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 10px;
	margin-top: 6px;
	text-align: center;
}
.holmes-hero-subtitle {
	margin: 0;
	font-size: 13.5px;
	color: var(--holmes-ink-soft);
	font-weight: 500;
}
.holmes-cap-strip {
	display: flex;
	flex-wrap: wrap;
	justify-content: center;
	gap: 6px;
}
.holmes-cap-chip {
	display: inline-flex;
	align-items: center;
	gap: 5px;
	font-size: 11.5px;
	padding: 5px 10px;
	border-radius: 999px;
	color: var(--holmes-ink-soft);
	background: var(--holmes-surface);
	border: 0.5px solid var(--holmes-border);
	box-shadow: 0 1px 2px rgba(0, 0, 0, 0.05);
}
.holmes-cap-chip-brass {
	color: var(--holmes-brass);
	border-color: var(--holmes-border-strong);
	background: rgba(229, 169, 60, 0.10);
	font-weight: 650;
}
.holmes-live-dot {
	width: 6px;
	height: 6px;
	border-radius: 50%;
	background: #10b981;
	box-shadow: 0 0 0 2.5px rgba(16, 185, 129, 0.24);
}

[data-composer-seat]:has(.pXSMma_root) .uV2eYG_card {
	border-radius: 18px !important;
	border-color: var(--holmes-border) !important;
	box-shadow: var(--holmes-shadow) !important;
}
[data-composer-seat]:has(.pXSMma_root) .uV2eYG_card:focus-within {
	border-color: var(--holmes-border-strong) !important;
	box-shadow: 0 16px 40px -12px rgba(229, 169, 60, 0.22), 0 0 0 3px rgba(229, 169, 60, 0.11) !important;
}
[data-lexical-editor="true"] { caret-color: var(--holmes-brass) !important; }
[role="dialog"] { background-color: var(--dsw-alias-bg-elevated, var(--holmes-surface)) !important; }

/* ── One-Click Hackathon Demo Case Gallery ───────────────────────────────── */
.holmes-demos-host {
	box-sizing: border-box;
	width: 100%;
	margin-top: 14px;
}
.holmes-demos-header {
	display: flex;
	align-items: center;
	justify-content: space-between;
	margin-bottom: 8px;
	padding: 0 2px;
	font-size: 12px;
	font-weight: 650;
	color: var(--holmes-ink-muted);
}
.holmes-demos-grid {
	display: grid;
	grid-template-columns: repeat(2, minmax(0, 1fr));
	gap: 10px;
}
@media (max-width: 560px) {
	.holmes-demos-grid { grid-template-columns: 1fr; }
}
.holmes-demo-card {
	appearance: none;
	text-align: left;
	cursor: pointer;
	display: flex;
	align-items: center;
	gap: 11px;
	padding: 9px 11px;
	border-radius: 14px;
	background: var(--holmes-surface);
	border: 1px solid var(--holmes-border);
	box-shadow: var(--holmes-shadow);
	transition: transform 0.18s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.18s ease, box-shadow 0.18s ease, background 0.18s ease;
}
.holmes-demo-card:hover {
	transform: translateY(-2px);
	background: var(--holmes-surface-hover);
	border-color: var(--holmes-border-strong);
	box-shadow: var(--holmes-shadow-hover);
}
.holmes-demo-thumb {
	width: 54px;
	height: 54px;
	border-radius: 10px;
	object-fit: cover;
	flex-shrink: 0;
	border: 1px solid var(--holmes-border);
	background: #0d111a;
}
.holmes-demo-body {
	min-width: 0;
	flex: 1;
	display: flex;
	flex-direction: column;
	gap: 3px;
}
.holmes-demo-top {
	display: flex;
	flex-direction: column;
	align-items: flex-start;
	gap: 3px;
}
.holmes-demo-badge {
	font-size: 10px;
	font-weight: 700;
	padding: 1.5px 7px;
	border-radius: 999px;
	flex-shrink: 0;
}
.holmes-demo-badge.crimson { color: #fb7185; background: rgba(244, 63, 94, 0.15); border: 0.5px solid rgba(244, 63, 94, 0.36); }
.holmes-demo-badge.amber { color: #fbbf24; background: rgba(245, 158, 11, 0.15); border: 0.5px solid rgba(245, 158, 11, 0.36); }
.holmes-demo-badge.cyan { color: #38bdf8; background: rgba(56, 189, 248, 0.15); border: 0.5px solid rgba(56, 189, 248, 0.36); }
.holmes-demo-badge.emerald { color: #34d399; background: rgba(16, 185, 129, 0.15); border: 0.5px solid rgba(16, 185, 129, 0.36); }
:root[data-theme="light"] .holmes-demo-badge.crimson, body[data-theme="light"] .holmes-demo-badge.crimson { color: #be123c; background: rgba(225, 29, 72, 0.10); border-color: rgba(225, 29, 72, 0.30); }
:root[data-theme="light"] .holmes-demo-badge.amber, body[data-theme="light"] .holmes-demo-badge.amber { color: #9a3412; background: rgba(217, 119, 6, 0.12); border-color: rgba(217, 119, 6, 0.34); }
:root[data-theme="light"] .holmes-demo-badge.cyan, body[data-theme="light"] .holmes-demo-badge.cyan { color: #0369a1; background: rgba(2, 132, 199, 0.10); border-color: rgba(2, 132, 199, 0.30); }
:root[data-theme="light"] .holmes-demo-badge.emerald, body[data-theme="light"] .holmes-demo-badge.emerald { color: #047857; background: rgba(5, 150, 105, 0.10); border-color: rgba(5, 150, 105, 0.30); }
.holmes-demo-title {
	font-size: 12.5px;
	font-weight: 680;
	line-height: 1.3;
	color: var(--holmes-ink);
	word-break: break-word;
}
.holmes-demo-sub {
	font-size: 11px;
	line-height: 1.38;
	color: var(--holmes-ink-muted);
	display: -webkit-box;
	-webkit-line-clamp: 2;
	-webkit-box-orient: vertical;
	overflow: hidden;
}

/* ── Forensic Verdict Card (tool.call.toolview) ──────────────────────────── */
.holmes-card {
	margin: 8px 0;
	border-radius: 16px;
	background: var(--holmes-surface);
	border: 1px solid var(--holmes-border);
	box-shadow: var(--holmes-shadow);
	overflow: hidden;
	color: var(--holmes-ink);
	font-family: "PingFang SC", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
.holmes-card-head {
	padding: 12px 16px;
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 10px;
	flex-wrap: wrap;
	background: linear-gradient(90deg, rgba(229, 169, 60, 0.10) 0%, rgba(56, 189, 248, 0.06) 100%);
	border-bottom: 1px solid var(--holmes-border);
}
.holmes-card-brand {
	display: flex;
	align-items: center;
	gap: 8px;
	font-size: 13px;
	font-weight: 700;
	color: var(--holmes-brass);
}
.holmes-card-body {
	padding: 16px;
	display: flex;
	flex-direction: column;
	gap: 14px;
}
.holmes-verdict-row {
	display: grid;
	grid-template-columns: 164px 1fr;
	gap: 16px;
	align-items: center;
}
@media (max-width: 600px) {
	.holmes-verdict-row { grid-template-columns: 1fr; }
}
.holmes-gauge-panel {
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	padding: 10px 8px 8px;
	border-radius: 12px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
}
.holmes-gauge-num {
	font-size: 28px;
	font-weight: 850;
	font-variant-numeric: tabular-nums;
	line-height: 1.05;
	margin-top: -8px;
}
.holmes-gauge-sub {
	font-size: 10.5px;
	color: var(--holmes-ink-muted);
	margin-top: 2px;
}
.holmes-verdict-info {
	display: flex;
	flex-direction: column;
	gap: 8px;
	min-width: 0;
}
.holmes-pill-row {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 6px;
}
.holmes-verdict-pill {
	font-size: 12.5px;
	font-weight: 800;
	padding: 3.5px 10px;
	border-radius: 999px;
	letter-spacing: 0.02em;
}
.holmes-meta-pill {
	font-size: 11px;
	font-weight: 600;
	padding: 3px 8px;
	border-radius: 999px;
	background: var(--holmes-surface-2);
	border: 0.5px solid var(--holmes-border);
	color: var(--holmes-ink-soft);
}
.holmes-summary-text {
	margin: 0;
	font-size: 13.5px;
	line-height: 1.55;
	font-weight: 600;
	color: var(--holmes-ink);
}
.holmes-ev-ul {
	margin: 0;
	padding-left: 18px;
	font-size: 12.5px;
	line-height: 1.55;
	color: var(--holmes-ink-soft);
}
.holmes-ev-ul li { margin-bottom: 3px; }

/* ── Collapsible Prosecutor vs Defender ──────────────────────────────────── */
.holmes-debate-toggle {
	appearance: none;
	width: 100%;
	display: flex;
	align-items: center;
	justify-content: space-between;
	padding: 8px 12px;
	border-radius: 10px;
	background: var(--holmes-surface-2);
	border: 0.5px solid var(--holmes-border);
	color: var(--holmes-ink);
	font-size: 12px;
	font-weight: 680;
	cursor: pointer;
}
.holmes-debate-toggle:hover { border-color: var(--holmes-border-strong); }
.holmes-debate-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 10px;
	margin-top: 8px;
}
@media (max-width: 600px) {
	.holmes-debate-grid { grid-template-columns: 1fr; }
}
.holmes-debate-box {
	padding: 10px 12px;
	border-radius: 10px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
	font-size: 12px;
}
.holmes-debate-box.pros { border-color: rgba(244, 63, 94, 0.34); }
.holmes-debate-box.def { border-color: rgba(16, 185, 129, 0.34); }
.holmes-debate-box h5 { margin: 0 0 6px; font-size: 12px; font-weight: 750; }
.holmes-debate-box ul { margin: 0; padding-left: 16px; color: var(--holmes-ink-soft); line-height: 1.5; }

/* ── Visual Evidence Filmstrip ───────────────────────────────────────────── */
.holmes-filmstrip-wrap {
	display: flex;
	flex-direction: column;
	gap: 6px;
}
.holmes-filmstrip-label {
	font-size: 11.5px;
	font-weight: 700;
	color: var(--holmes-brass);
	display: flex;
	align-items: center;
	justify-content: space-between;
}
.holmes-filmstrip {
	display: flex;
	gap: 10px;
	overflow-x: auto;
	padding-bottom: 4px;
}
.holmes-thumb-btn {
	appearance: none;
	flex: 0 0 132px;
	padding: 0;
	border-radius: 10px;
	overflow: hidden;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
	cursor: pointer;
	text-align: left;
	transition: transform 0.16s ease, border-color 0.16s ease;
}
.holmes-thumb-btn:hover {
	transform: translateY(-2px);
	border-color: var(--holmes-cyan);
}
.holmes-thumb-btn img {
	width: 100%;
	height: 86px;
	object-fit: cover;
	display: block;
	background: #080b12;
}
.holmes-thumb-cap {
	padding: 5px 7px;
	font-size: 10.5px;
	color: var(--holmes-ink-soft);
	white-space: nowrap;
	overflow: hidden;
	text-overflow: ellipsis;
}

/* ── Running Stream Steps ────────────────────────────────────────────────── */
.holmes-running-steps {
	display: flex;
	flex-direction: column;
	gap: 6px;
}
.holmes-step-row {
	display: flex;
	align-items: center;
	gap: 8px;
	padding: 6px 10px;
	border-radius: 8px;
	background: var(--holmes-surface-2);
	font-size: 12px;
	color: var(--holmes-ink-soft);
}
.holmes-step-dot {
	width: 8px;
	height: 8px;
	border-radius: 50%;
	flex-shrink: 0;
}
.holmes-step-dot.running {
	background: #38bdf8;
	box-shadow: 0 0 8px #38bdf8;
	animation: holmesPulseGlow 1.1s ease-in-out infinite;
}
.holmes-step-dot.done { background: #10b981; }
.holmes-step-dot.error { background: #f43f5e; }

/* ── Card Actions & TurnTail Strip ───────────────────────────────────────── */
.holmes-action-strip {
	display: flex;
	flex-wrap: wrap;
	align-items: center;
	gap: 8px;
	padding-top: 6px;
}
.holmes-btn {
	appearance: none;
	display: inline-flex;
	align-items: center;
	gap: 6px;
	padding: 6px 12px;
	border-radius: 999px;
	font-size: 12px;
	font-weight: 650;
	cursor: pointer;
	border: 1px solid var(--holmes-border-strong);
	background: rgba(229, 169, 60, 0.12);
	color: var(--holmes-ink);
	transition: transform 0.15s ease, background 0.15s ease, border-color 0.15s ease;
}
.holmes-btn:hover {
	transform: translateY(-1px);
	background: rgba(229, 169, 60, 0.22);
	border-color: var(--holmes-brass);
}
.holmes-btn-cyan {
	border-color: rgba(56, 189, 248, 0.40);
	background: rgba(56, 189, 248, 0.12);
}
.holmes-btn-cyan:hover {
	background: rgba(56, 189, 248, 0.22);
	border-color: #38bdf8;
}
.holmes-turntail {
	margin: 8px 0 4px;
	padding: 9px 12px;
	border-radius: 12px;
	background: linear-gradient(90deg, rgba(229, 169, 60, 0.10), rgba(56, 189, 248, 0.08));
	border: 1px solid var(--holmes-border);
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 10px;
	flex-wrap: wrap;
}

/* ── Animated Anime Detective Holmes Mascot Widget (shell.overlay) ───────── */
.holmes-mascot-root {
	position: fixed;
	z-index: 950;
	pointer-events: auto;
	user-select: none;
	touch-action: none;
	font-family: "PingFang SC", -apple-system, BlinkMacSystemFont, sans-serif;
}
.holmes-mascot-stage {
	position: relative;
	width: 176px;
	display: flex;
	flex-direction: column;
	align-items: center;
}
.holmes-mascot-bubble {
	position: absolute;
	bottom: calc(100% + 6px);
	right: 0;
	width: 178px;
	max-width: 178px;
	padding: 7px 10px;
	border-radius: 12px 12px 4px 12px;
	background: rgba(16, 22, 36, 0.94);
	color: #f4efe4;
	border: 1px solid rgba(229, 169, 60, 0.48);
	backdrop-filter: blur(12px);
	box-shadow: 0 10px 26px rgba(0, 0, 0, 0.44);
	font-size: 11px;
	line-height: 1.44;
	pointer-events: auto;
}
.holmes-mascot-canvas {
	position: relative;
	width: 158px;
	height: 172px;
	display: flex;
	align-items: flex-end;
	justify-content: center;
	cursor: grab;
}
.holmes-mascot-canvas:active { cursor: grabbing; }
.holmes-mascot-fx {
	position: absolute;
	inset: 0;
	pointer-events: none;
	overflow: visible;
}
.holmes-mascot-sprite {
	position: relative;
	z-index: 2;
	max-width: 152px;
	max-height: 162px;
	object-fit: contain;
	filter: drop-shadow(0 10px 18px rgba(0, 0, 0, 0.45));
	pointer-events: none;
}
.holmes-mascot-state-idle .holmes-mascot-sprite { animation: holmesFloat 3.8s ease-in-out infinite; }
.holmes-mascot-state-thinking .holmes-mascot-sprite { animation: holmesBreathe 2.3s ease-in-out infinite; }
.holmes-mascot-state-tool_calling .holmes-mascot-sprite { animation: holmesBreathe 1.9s ease-in-out infinite; }
.holmes-mascot-state-verdict_fake .holmes-mascot-sprite { animation: holmesImpactShake 0.48s ease-out 1, holmesBreathe 3.2s ease-in-out 0.5s infinite; }
.holmes-mascot-state-verdict_real .holmes-mascot-sprite { animation: holmesFloat 3.2s ease-in-out infinite; }
.holmes-mascot-state-verdict_uncertain .holmes-mascot-sprite { animation: holmesBreathe 2.8s ease-in-out infinite; }

.holmes-mascot-scanline {
	position: absolute;
	left: 14px;
	right: 14px;
	top: 12px;
	height: 3px;
	z-index: 4;
	border-radius: 999px;
	background: linear-gradient(90deg, transparent, #38bdf8, #e0f2fe, #38bdf8, transparent);
	box-shadow: 0 0 14px 3px rgba(56, 189, 248, 0.72);
	animation: holmesScanline 1.65s linear infinite;
	pointer-events: none;
}
.holmes-mascot-stamp {
	position: absolute;
	top: 6px;
	left: 2px;
	z-index: 5;
	padding: 3px 8px;
	border-radius: 6px;
	font-size: 10.5px;
	font-weight: 850;
	letter-spacing: 0.04em;
	pointer-events: none;
	animation: holmesStampPop 0.36s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}
.holmes-mascot-stamp.fake {
	color: #fff;
	background: rgba(244, 63, 94, 0.92);
	border: 1.5px solid #fda4af;
	box-shadow: 0 4px 16px rgba(244, 63, 94, 0.55);
}
.holmes-mascot-stamp.real {
	color: #ecfdf5;
	background: rgba(16, 185, 129, 0.90);
	border: 1.5px solid #6ee7b7;
	box-shadow: 0 4px 16px rgba(16, 185, 129, 0.50);
}
.holmes-mascot-stamp.uncertain {
	color: #1c1917;
	background: rgba(251, 191, 36, 0.94);
	border: 1.5px solid #fef08a;
}

.holmes-mascot-dock {
	position: relative;
	z-index: 4;
	width: 100%;
	margin-top: -6px;
	padding: 6px 9px;
	border-radius: 12px;
	background: rgba(13, 17, 26, 0.88);
	border: 1px solid rgba(229, 169, 60, 0.36);
	backdrop-filter: blur(10px);
	box-shadow: 0 8px 22px rgba(0, 0, 0, 0.40);
	display: flex;
	flex-direction: column;
	gap: 5px;
}
.holmes-mascot-status-row {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 6px;
}
.holmes-mascot-status-text {
	font-size: 10.5px;
	font-weight: 700;
	color: #f7d27c;
	white-space: nowrap;
	overflow: hidden;
	text-overflow: ellipsis;
}
.holmes-mascot-mini-btn {
	appearance: none;
	border: 1px solid rgba(247, 210, 124, 0.42);
	background: rgba(229, 169, 60, 0.20);
	color: #fef3c7;
	width: 20px;
	height: 20px;
	border-radius: 50%;
	font-size: 11.5px;
	font-weight: 700;
	line-height: 1;
	cursor: pointer;
	display: inline-flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
}
.holmes-mascot-mini-btn:hover { background: rgba(229, 169, 60, 0.42); color: #ffffff; border-color: rgba(254, 243, 199, 0.75); }
.holmes-mood-dots {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 4px;
}
.holmes-mood-dot {
	appearance: none;
	border: 1.5px solid rgba(255, 255, 255, 0.25);
	width: 13px;
	height: 13px;
	border-radius: 50%;
	cursor: pointer;
	padding: 0;
	transition: transform 0.14s ease, box-shadow 0.14s ease;
}
.holmes-mood-dot:hover { transform: scale(1.22); }
.holmes-mood-dot.active {
	border-color: #ffffff;
	transform: scale(1.2);
	box-shadow: 0 0 8px currentColor;
}
.holmes-mascot-fab {
	appearance: none;
	width: 54px;
	height: 54px;
	border-radius: 50%;
	padding: 2px;
	background: linear-gradient(135deg, #f7d27c, #e5a93c, #38bdf8);
	border: none;
	box-shadow: 0 8px 26px rgba(229, 169, 60, 0.45);
	cursor: pointer;
	overflow: hidden;
	transition: transform 0.18s ease;
}
.holmes-mascot-fab:hover { transform: scale(1.08); }
.holmes-mascot-fab img {
	width: 100%;
	height: 100%;
	border-radius: 50%;
	object-fit: cover;
	display: block;
	background: #0d111a;
}

/* ── Fullscreen Forensic Lightbox Modal ──────────────────────────────────── */
.holmes-lightbox-backdrop {
	position: fixed;
	inset: 0;
	z-index: 2000;
	background: rgba(6, 9, 15, 0.88);
	backdrop-filter: blur(10px);
	pointer-events: auto;
	display: flex;
	flex-direction: column;
	padding: 18px 24px;
	color: #f3efe6;
	font-family: "PingFang SC", -apple-system, sans-serif;
}
.holmes-lightbox-bar {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 12px;
	padding-bottom: 12px;
	border-bottom: 1px solid rgba(229, 169, 60, 0.25);
}
.holmes-lightbox-stage {
	flex: 1;
	min-height: 0;
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 16px;
	overflow: auto;
	padding: 16px 0;
}
.holmes-lightbox-pane {
	flex: 1;
	height: 100%;
	min-width: 0;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	background: rgba(13, 17, 26, 0.82);
	border: 1px solid rgba(255, 255, 255, 0.10);
	border-radius: 14px;
	overflow: auto;
	padding: 12px;
}
.holmes-lightbox-pane img {
	max-width: 100%;
	max-height: 100%;
	object-fit: contain;
	transition: transform 0.2s ease;
	transform-origin: center center;
}

/* ── Right-Sidebar Caseboard Pane ────────────────────────────────────────── */
.holmes-caseboard {
	height: 100%;
	overflow-y: auto;
	padding: 14px;
	display: flex;
	flex-direction: column;
	gap: 14px;
	color: var(--holmes-ink);
	font-family: "PingFang SC", -apple-system, BlinkMacSystemFont, sans-serif;
}
.holmes-cb-canvas-wrap {
	position: relative;
	width: 100%;
	border-radius: 12px;
	overflow: hidden;
	background: #080b12;
	border: 1px solid var(--holmes-border);
}
.holmes-cb-canvas-wrap img {
	width: 100%;
	display: block;
}
.holmes-cb-svg {
	position: absolute;
	inset: 0;
	width: 100%;
	height: 100%;
}
.holmes-cb-box-list {
	display: flex;
	flex-direction: column;
	gap: 6px;
}
.holmes-cb-box-item {
	appearance: none;
	text-align: left;
	padding: 7px 10px;
	border-radius: 9px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
	color: var(--holmes-ink);
	font-size: 11.5px;
	cursor: pointer;
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 8px;
}
.holmes-cb-box-item.active, .holmes-cb-box-item:hover {
	border-color: var(--holmes-cyan);
	background: rgba(56, 189, 248, 0.12);
}
.holmes-cb-meta-grid {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 8px;
}
.holmes-cb-meta-card {
	padding: 8px 10px;
	border-radius: 9px;
	background: var(--holmes-surface-2);
	border: 0.5px solid var(--holmes-border);
}
.holmes-cb-meta-k { font-size: 10.5px; color: var(--holmes-ink-muted); }
.holmes-cb-meta-v { font-size: 12px; font-weight: 700; color: var(--holmes-ink); margin-top: 2px; word-break: break-all; }

/* ── Clickable Benchmark Ledger Modal (Dark + Parchment Dual-Theme) ──────── */
.holmes-cap-chip-btn {
	appearance: none;
	cursor: pointer;
	font-family: inherit;
	transition: transform 0.14s ease, box-shadow 0.16s ease, background 0.16s ease;
}
.holmes-cap-chip-btn:hover {
	transform: translateY(-1px);
	box-shadow: 0 4px 14px rgba(229, 169, 60, 0.28);
	background: rgba(229, 169, 60, 0.18);
}
.holmes-bench-backdrop {
	position: fixed;
	inset: 0;
	z-index: 99999;
	background: rgba(7, 10, 18, 0.72);
	backdrop-filter: blur(8px);
	display: flex;
	align-items: center;
	justify-content: center;
	padding: 20px;
}
.holmes-bench-modal {
	width: min(860px, 95vw);
	max-height: 88vh;
	overflow-y: auto;
	border-radius: 18px;
	background: var(--holmes-surface);
	border: 1px solid var(--holmes-border-strong);
	box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
	color: var(--holmes-ink);
	padding: 20px 22px;
	font-family: "PingFang SC", -apple-system, BlinkMacSystemFont, sans-serif;
}
.holmes-bench-head {
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: 12px;
	padding-bottom: 12px;
	border-bottom: 1px solid var(--holmes-border);
	margin-bottom: 14px;
}
.holmes-bench-close {
	appearance: none;
	width: 30px;
	height: 30px;
	border-radius: 999px;
	border: 1px solid var(--holmes-border);
	background: var(--holmes-surface-2);
	color: var(--holmes-ink);
	font-size: 16px;
	cursor: pointer;
}
.holmes-bench-kpis {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(175px, 1fr));
	gap: 10px;
	margin-bottom: 14px;
}
.holmes-bench-kpi {
	padding: 10px 12px;
	border-radius: 12px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
}
.holmes-bench-kpi-v { font-size: 20px; font-weight: 800; color: var(--holmes-brass); line-height: 1.3; }
.holmes-bench-kpi-k { font-size: 11px; color: var(--holmes-ink-muted); margin-top: 3px; }
.holmes-bench-tbl {
	width: 100%;
	border-collapse: collapse;
	font-size: 11.5px;
	margin-top: 8px;
}
.holmes-bench-tbl th, .holmes-bench-tbl td {
	padding: 7px 8px;
	text-align: right;
	border-bottom: 1px solid var(--holmes-border);
}
.holmes-bench-tbl th:first-child, .holmes-bench-tbl td:first-child,
.holmes-bench-tbl th:nth-child(2), .holmes-bench-tbl td:nth-child(2) {
	text-align: left;
}
.holmes-bench-tbl th {
	color: var(--holmes-ink-muted);
	font-weight: 650;
	background: var(--holmes-surface-2);
}
.holmes-bench-tbl tr.holmes-bench-hi td {
	font-weight: 700;
	color: var(--holmes-brass);
}
.holmes-bench-tabs {
	display: flex;
	gap: 8px;
	margin-bottom: 14px;
	border-bottom: 1px solid var(--holmes-border);
	padding-bottom: 10px;
}
.holmes-bench-tab {
	appearance: none;
	border: 1px solid var(--holmes-border);
	background: var(--holmes-surface-2);
	color: var(--holmes-ink-muted);
	border-radius: 999px;
	padding: 6px 14px;
	font-size: 12px;
	font-weight: 650;
	cursor: pointer;
	transition: all 0.16s ease;
}
.holmes-bench-tab:hover {
	color: var(--holmes-ink);
	border-color: var(--holmes-border-strong);
}
.holmes-bench-tab.active {
	background: rgba(229, 169, 60, 0.16);
	color: var(--holmes-brass);
	border-color: var(--holmes-brass);
}
.holmes-arch-pipeline {
	display: grid;
	grid-template-columns: repeat(3, minmax(0, 1fr));
	gap: 10px;
	margin-bottom: 14px;
}
.holmes-arch-card {
	padding: 12px 13px;
	border-radius: 12px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
	display: flex;
	flex-direction: column;
	gap: 6px;
}
.holmes-arch-badge {
	display: inline-flex;
	align-self: flex-start;
	padding: 2px 8px;
	border-radius: 999px;
	font-size: 10.5px;
	font-weight: 700;
	color: #7d4f08;
	background: rgba(147, 95, 13, 0.08);
	border: 1px solid rgba(147, 95, 13, 0.28);
}
html.dark .holmes-arch-badge,
body.dark .holmes-arch-badge,
[data-theme="dark"] .holmes-arch-badge,
[data-color-scheme="dark"] .holmes-arch-badge {
	color: var(--holmes-brass);
	background: rgba(229, 169, 60, 0.14);
	border-color: rgba(229, 169, 60, 0.3);
}
.holmes-arch-title {
	font-size: 13px;
	font-weight: 750;
	color: var(--holmes-ink);
}
.holmes-arch-desc {
	font-size: 11.5px;
	line-height: 1.55;
	color: var(--holmes-ink-muted);
}
.holmes-arch-formula {
	margin-top: 2px;
	padding: 6px 8px;
	border-radius: 8px;
	background: var(--holmes-surface);
	border: 1px dashed var(--holmes-border-strong);
	font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
	font-size: 10.5px;
	line-height: 1.45;
	color: var(--holmes-ink);
}
.holmes-arch-regimes {
	display: grid;
	grid-template-columns: repeat(3, minmax(0, 1fr));
	gap: 10px;
	margin-bottom: 12px;
}
.holmes-arch-shield-bar {
	padding: 10px 12px;
	border-radius: 12px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
	font-size: 11.5px;
	line-height: 1.6;
	color: var(--holmes-ink-muted);
}
@media (max-width: 720px) {
	.holmes-arch-pipeline,
	.holmes-arch-regimes {
		grid-template-columns: 1fr;
	}
}
.holmes-telem-box {
	display: flex;
	flex-direction: column;
	gap: 8px;
	padding: 10px 12px;
	border-radius: 12px;
	background: var(--holmes-surface-2);
	border: 1px solid var(--holmes-border);
}
.holmes-telem-cell {
	padding: 7px 10px;
	border-radius: 9px;
	background: var(--holmes-surface);
	border: 1px solid var(--holmes-border);
}
`;

		// ── Brand Medallion Components ───────────────────────────────────────────────
		function HolmesMedallion({ size = 24, hero = false }) {
			const px = hero ? Math.max(size, 52) : size;
			return jsx.jsx("span", {
				className: hero ? "holmes-medallion holmes-medallion-hero" : "holmes-medallion",
				style: { width: px, height: px },
				"aria-label": "Holmes 福尔摩斯 221B",
				children: jsx.jsx("img", {
					src: assetUrl("holmes-avatar.png"),
					alt: "Holmes",
					onError: (e) => handleMascotImgError(e, "holmes-avatar.png"),
				}),
			});
		}

		function SidebarBrandMark({ size }) {
			return jsx.jsx(HolmesMedallion, { size: size || 26, hero: false });
		}

		function SidebarBrandName() {
			return jsx.jsxs("span", {
				className: "holmes-sidebar-lockup",
				children: [
					jsx.jsx("span", { className: "holmes-sidebar-name", children: "Holmes" }),
					jsx.jsx("span", { className: "holmes-sidebar-pill", children: "福尔摩斯 221B" }),
				],
			});
		}

		// ── Composer Helpers (Prompt + 1-Click Demo Image Attachment) ────────────────
		function insertPromptIntoComposer(text) {
			const editor = document.querySelector('[data-lexical-editor="true"]');
			if (!editor) return;
			editor.focus();
			try {
				const sel = window.getSelection();
				const range = document.createRange();
				range.selectNodeContents(editor);
				sel.removeAllRanges();
				sel.addRange(range);
				document.execCommand("insertText", false, text);
			} catch (_) {
				editor.textContent = text;
				editor.dispatchEvent(new Event("input", { bubbles: true }));
			}
		}

		async function attachDemoCaseToComposer(demo) {
			const { bus } = ensureHolmesRuntime();
			try {
				const resp = await fetch(demo.url);
				if (!resp.ok) throw new Error("fetch_demo_failed");
				const blob = await resp.blob();
				const mime = blob.type && blob.type.startsWith("image/") ? blob.type : "image/jpeg";
				const file = new File([blob], demo.filename || "demo_case.jpg", { type: mime });
				const dt = new DataTransfer();
				dt.items.add(file);

				// Strategy 1: synthetic paste into Lexical composer (handled by dsh-client-ui-conversation)
				const editor = document.querySelector('[data-lexical-editor="true"]');
				let dispatched = false;
				if (editor) {
					editor.focus();
					try {
						const pasteEv = new ClipboardEvent("paste", {
							bubbles: true,
							cancelable: true,
							clipboardData: dt,
						});
						editor.dispatchEvent(pasteEv);
						dispatched = true;
					} catch (_) {}
				}

				// Strategy 2: synthetic drop onto composer card (handled by dsh-client-ui-attachment)
				if (!dispatched) {
					const target =
						document.querySelector("[data-composer-card]") ||
						document.querySelector("[data-composer-seat]") ||
						document.body;
					try {
						const dropEv = new DragEvent("drop", {
							bubbles: true,
							cancelable: true,
							dataTransfer: dt,
						});
						target.dispatchEvent(dropEv);
						dispatched = true;
					} catch (_) {}
				}

				// Strategy 3: file input inside composer if present
				if (!dispatched) {
					const input = document.querySelector('[data-composer-seat] input[type="file"]');
					if (input) {
						input.files = dt.files;
						input.dispatchEvent(new Event("change", { bubbles: true }));
					}
				}

				setTimeout(() => {
					insertPromptIntoComposer(demo.prompt || "请调用 holmes_investigate 对这张图片做全面 AI 鉴伪取证分析。");
				}, 120);

				bus.emit("mascot:speak", {
					state: "thinking",
					text: `卷宗《${demo.title}》已装入！按下回车，立即启动贝克街 221B 像素级取证。`,
				});
			} catch (_) {
				insertPromptIntoComposer(
					`${demo.prompt || "请调用 holmes_investigate 鉴伪分析"}（案例文件：${demo.filename}）`
				);
			}
		}

		const BENCHMARK_ROWS = [
			{ split: "acad_test400 密封盲测 (stripped)", ver: "Holmes 221B 四轨正交 (B 0.9979 / C 0.9972 / D 1.0000!)", acc: "94.5%", fpr: "4.0%", auc: "0.9893", eer: "5.5%", t5: "94.5%", hi: true },
			{ split: "acad_test400 密封盲测 (raw 原图)", ver: "Holmes 221B 四轨正交 (A 0.9751 / B 0.9990 / D 0.9919)", acc: "94.8%", fpr: "5.5%", auc: "0.9894", eer: "5.0%", t5: "95.0%", hi: true },
			{ split: "acad_dev1000 主测 (stripped Q78)", ver: "Holmes 221B 四轨正交 (U7 未见集 0.9825 / Acc 94.4%)", acc: "94.6%", fpr: "4.4%", auc: "0.9859", eer: "4.6%", t5: "95.4%", hi: true },
			{ split: "高斯模糊 σ=1.0+Q82 (dev300)", ver: "Holmes 221B 四轨正交 (四分层均 ≥ 0.978)", acc: "94.0%", fpr: "8.7%", auc: "0.9847", eer: "6.0%", t5: "90.7%", hi: true },
			{ split: "对抗重压 JPEG Q55 (dev300)", ver: "Holmes 221B 四轨正交 (B=1.0000 / Prec 94.4%)", acc: "92.0%", fpr: "5.3%", auc: "0.9791", eer: "7.3%", t5: "87.3%", hi: true },
			{ split: "社媒转码 WebP Q75 (dev300)", ver: "Holmes 221B 四轨正交 (Prec 97.5% / FPR 2.0%)", acc: "88.3%", fpr: "2.0%", auc: "0.9638", eer: "8.7%", t5: "85.3%", hi: true },
			{ split: "降采样 0.6×+Q82 (dev300)", ver: "Holmes 221B 四轨正交 (A 153px 0.9870 / Prec 94.4%)", acc: "87.3%", fpr: "4.7%", auc: "0.9528", eer: "11.3%", t5: "82.7%", hi: true },
			{ split: "对比 · acad_test400 (stripped)", ver: "Holmes-VisualProbe (仅开源纯 CPU ONNX 探针)", acc: "88.0%", fpr: "7.5%", auc: "0.9318", eer: "12.0%", t5: "77.0%", hi: false },
			{ split: "对比 · acad_test400 (stripped)", ver: "Zero-Shot Qwen4-35B (同基座纯 MLLM)", acc: "69.8%", fpr: "1.5%", auc: "0.7889", eer: "32.0%", t5: "44.5%", hi: false },
			{ split: "对比 · acad_test400 (stripped)", ver: "CommunityForensics-ViT (CVPR'25 公开榜首)", acc: "58.3%", fpr: "0.5%", auc: "0.7459", eer: "32.0%", t5: "36.5%", hi: false },
			{ split: "对比 · acad_test400 (stripped)", ver: "Ateeqq-SigLIP (HF 高下载 AI 检测模型)", acc: "62.0%", fpr: "26.0%", auc: "0.6874", eer: "36.5%", t5: "18.5%", hi: false },
		];

		// ── Hero Meta + Curated One-Click Demo Case Gallery ──────────────────────────
		function HolmesHeroMeta() {
			const [benchOpen, setBenchOpen] = React.useState(false);
			const [benchTab, setBenchTab] = React.useState("ledger");
			React.useEffect(() => {
				if (!benchOpen) return;
				const onKey = (ev) => {
					if (ev.key === "Escape") setBenchOpen(false);
				};
				window.addEventListener("keydown", onKey);
				return () => window.removeEventListener("keydown", onKey);
			}, [benchOpen]);

			return jsx.jsxs("div", {
				className: "holmes-hero-meta",
				children: [
					jsx.jsx("p", {
						className: "holmes-hero-subtitle",
						children: "贝克街 221B · 独立 AI 图像鉴伪与深度伪造（Deepfake）像素级取证实验室",
					}),
					benchOpen &&
						jsx.jsx("div", {
							className: "holmes-bench-backdrop",
							onClick: (e) => {
								if (e.target === e.currentTarget) setBenchOpen(false);
							},
							children: jsx.jsxs("div", {
								className: "holmes-bench-modal",
								role: "dialog",
								"aria-label": "Holmes 221B 实验室评测台账与架构",
								children: [
									jsx.jsxs("div", {
										className: "holmes-bench-head",
										children: [
											jsx.jsxs("div", {
												children: [
													jsx.jsx("div", { style: { fontSize: 16, fontWeight: 800 }, children: "🔎 Holmes 221B (v35) · 纯学术零噪声基准与四轨正交引擎（1,400 张 · 30 类生成器）" }),
													jsx.jsx("div", { style: { fontSize: 11.5, color: "var(--holmes-ink-muted)", marginTop: 3 }, children: "严格零私有模型 · 线上 Qwen4-35B-A3B-FP8 + 纯 CPU 物理引擎 + 开源 Effort 双编码器 W8A32 ONNX" }),
												],
											}),
											jsx.jsx("button", {
												type: "button",
												className: "holmes-bench-close",
												onClick: () => setBenchOpen(false),
												children: "×",
											}),
										],
									}),
									jsx.jsxs("div", {
										className: "holmes-bench-tabs",
										role: "tablist",
										children: [
											jsx.jsx("button", {
												type: "button",
												role: "tab",
												"aria-selected": benchTab === "ledger",
												className: `holmes-bench-tab${benchTab === "ledger" ? " active" : ""}`,
												onClick: () => setBenchTab("ledger"),
												children: "📊 1,400 张纯学术基准战绩台账",
											}),
											jsx.jsx("button", {
												type: "button",
												role: "tab",
												"aria-selected": benchTab === "arch",
												className: `holmes-bench-tab${benchTab === "arch" ? " active" : ""}`,
												onClick: () => setBenchTab("arch"),
												children: "🧬 四轨正交架构、Effort 视觉探针与纯 CPU 物理公式",
											}),
										],
									}),
									benchTab === "ledger"
										? jsx.jsxs(React.Fragment, {
											children: [
												jsx.jsxs("div", {
													className: "holmes-bench-kpis",
													children: [
														jsx.jsxs("div", {
															className: "holmes-bench-kpi",
															children: [
																jsx.jsx("div", { className: "holmes-bench-kpi-v", children: "0.9893" }),
																jsx.jsx("div", { className: "holmes-bench-kpi-k", children: "密封盲测400张 AUC（原图 0.9894 · Acc 94.8% · D 局部改图 1.0000）" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-bench-kpi",
															children: [
																jsx.jsx("div", { className: "holmes-bench-kpi-v", children: "0.9859" }),
																jsx.jsx("div", { className: "holmes-bench-kpi-k", children: "千图主测 AUC（U7 0.9825 · Acc 94.6% · EER 4.6% · T@5 95.4%）" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-bench-kpi",
															children: [
																jsx.jsx("div", { className: "holmes-bench-kpi-v", children: "0.9847" }),
																jsx.jsx("div", { className: "holmes-bench-kpi-k", children: "对抗退化全面突破（Blur 0.9847 · Q55 0.9791 · WebP 0.9638 · S06 0.9528）" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-bench-kpi",
															children: [
																jsx.jsx("div", { className: "holmes-bench-kpi-v", children: "+0.243" }),
																jsx.jsx("div", { className: "holmes-bench-kpi-k", children: "领先 CVPR'25 CommunityForensics-ViT 盲测 AUC (+24.3%)" }),
															],
														}),
													],
												}),
												jsx.jsxs("table", {
													className: "holmes-bench-tbl",
													children: [
														jsx.jsx("thead", {
															children: jsx.jsxs("tr", {
																children: [
																	jsx.jsx("th", { children: "评测基准与攻击视角" }),
																	jsx.jsx("th", { children: "引擎版本" }),
																	jsx.jsx("th", { children: "Acc@50" }),
																	jsx.jsx("th", { children: "FPR" }),
																	jsx.jsx("th", { children: "ROC-AUC" }),
																	jsx.jsx("th", { children: "EER" }),
																	jsx.jsx("th", { children: "TPR@5%" }),
																],
															}),
														}),
														jsx.jsx("tbody", {
															children: BENCHMARK_ROWS.map((row, idx) =>
																jsx.jsxs(
																	"tr",
																	{
																		className: row.hi ? "holmes-bench-hi" : undefined,
																		children: [
																			jsx.jsx("td", { children: row.split }),
																			jsx.jsx("td", { children: row.ver }),
																			jsx.jsx("td", { children: row.acc }),
																			jsx.jsx("td", { children: row.fpr }),
																			jsx.jsx("td", { children: row.auc }),
																			jsx.jsx("td", { children: row.eer }),
																			jsx.jsx("td", { children: row.t5 }),
																		],
																	},
																	idx
																)
															),
														}),
													],
												}),
												jsx.jsxs("div", {
													style: { marginTop: 14, display: "flex", flexWrap: "wrap", gap: 6 },
													children: [
														jsx.jsx("span", { className: "holmes-cap-chip", children: "Rayleigh-Exact 16×16 奇数谐波复相位锁定 (PLV-16)" }),
														jsx.jsx("span", { className: "holmes-cap-chip", children: "JPEG-DCT-II 正交 8×8/16×16 镜像反对称相位 + 5区局部4×4" }),
														jsx.jsx("span", { className: "holmes-cap-chip", children: "YuNet 椭圆接缝 Face X-Ray + 奈奎斯特对角过剩 nyq_md" }),
														jsx.jsx("span", { className: "holmes-cap-chip", children: "es_d21 平滑抗模糊护栏 + 面背拉普拉斯反差" }),
													],
												}),
											],
										})
										: jsx.jsxs(React.Fragment, {
											children: [
												jsx.jsxs("div", {
													className: "holmes-arch-pipeline",
													children: [
														jsx.jsxs("div", {
															className: "holmes-arch-card",
															children: [
																jsx.jsx("span", { className: "holmes-arch-badge", children: "TRACK-1 · 视觉语义推理" }),
																jsx.jsx("div", { className: "holmes-arch-title", children: "并行双视角 Qwen4-35B + 盲审 Pass-2 + 有界 Pass-3" }),
																jsx.jsx("div", { className: "holmes-arch-desc", children: "Pass-1 全图初勘 ∥ 1:1 细节聚焦并行执行；分歧时触发 v25 零工具盲审对称 Pass-2（effort=medium）中位数仲裁；人脸落入 [40, 60] 争议区时自动触发逆方差有界 Pass-3 深审（|Δz|≤0.80，p50 零增量）。" }),
																jsx.jsx("div", { className: "holmes-arch-formula", children: "vlm_p2 = 0.85·med(P1a,P1b,P2_med) + 0.15·mean  |  |Δz_P3|≤0.80" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-arch-card",
															children: [
																jsx.jsx("span", { className: "holmes-arch-badge", children: "TRACK-2 · ~120ms 纯 CPU 物理取证" }),
																jsx.jsx("div", { className: "holmes-arch-title", children: "无训练 DSP 傅里叶相位 + 光学噪声" }),
																jsx.jsx("div", { className: "holmes-arch-desc", children: "零私有深度学习检测器！严格利用 2D 二面体偶-偶对称投影 M-M_EE 同步湮灭 JPEG 8×8 DCT-II 与 WebP VP8 4×4/16×16 环路去块对称伪影，在 48 维纯 8×8 奇模态与 PLV-16 上直接捕获跨编码生成器指纹。" }),
																jsx.jsx("div", { className: "holmes-arch-formula", children: "M_⊥ = M − M_EE ⇒ JPEG 8×8 & WebP VP8 ≡ 0  |  PLV-48(odd8)" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-arch-card",
															children: [
																jsx.jsx("span", { className: "holmes-arch-badge", children: "TRACK-3 · 开源双编码器 Effort 纯 CPU ONNX" }),
																jsx.jsx("div", { className: "holmes-arch-title", children: "ICML'25 Effort SVD-LoRA (CLIP-L/336 + DINOv2-L/392)" }),
																jsx.jsx("div", { className: "holmes-arch-desc", children: "零数据泄漏 1.4 万张学术退化语料训练，冻结主奇异方向仅微调 r=32 正交残差子空间，无损 MatMulNBits W8A32 量化纯 CPU 推理并生成像素级神经异常热力图；与 Pass-1 并行执行零增量耗时。" }),
																jsx.jsx("div", { className: "holmes-arch-formula", children: "z_4T = 0.78·z_3T + 0.22·clip(0.65·CLIP + 0.35·DINO − 0.617)" }),
															],
														}),
													],
												}),
												jsx.jsxs("div", {
													className: "holmes-arch-regimes",
													children: [
														jsx.jsxs("div", {
															className: "holmes-arch-card",
															children: [
																jsx.jsx("span", { className: "holmes-arch-badge", children: "REGIME 1 · ≥650px 高清原图/局部改图" }),
																jsx.jsx("div", { className: "holmes-arch-title", children: "H1 Bayer · H2 2D 二面体/VAE · H3 PLV-16 · H4 奇次梳" }),
																jsx.jsx("div", { className: "holmes-arch-desc", children: "叠加 Bayer CFA、H1 Bayer 相机无罪否决、双尺度边缘亮度-色度对齐 cl_cos2/cl2_cos2、尺度2 Bayer 绿通道超额 neg_gex_s2（DC_FF_raw=0.007）、v32 7视图多尺度 2D 二面体去对称 M-M_EE（kv_o8/kv_l8/kv2_o8/lp_o8，穿透原图/JPEG/WebP），以及 PLV-16 与跨尺度奇次子谐波梳状峰 H4。" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-arch-card",
															children: [
																jsx.jsx("span", { className: "holmes-arch-badge", children: "REGIME 2 · 300–650px 人像/换脸/修复" }),
																jsx.jsx("div", { className: "holmes-arch-title", children: "镜像反对称 + 面背反差 + es_d21 护栏" }),
																jsx.jsx("div", { className: "holmes-arch-desc", children: "针对 512px 换脸（InsightFace）、局部修复（SD-Inpaint）与数字人（HeyGen），融合 YuNet 面背拉普拉斯差 fb_lp_diff 与 v26 共模抵消亮度-色差轴向 PCA 主导度差 y_minus_cd_l1（RvR_B=0.00），并在模糊下自动切换 es_d21 护栏。" }),
															],
														}),
														jsx.jsxs("div", {
															className: "holmes-arch-card",
															children: [
																jsx.jsx("span", { className: "holmes-arch-badge", children: "REGIME 3 · <300px 视频帧/换脸裁剪" }),
																jsx.jsx("div", { className: "holmes-arch-title", children: "Face X-Ray 椭圆接缝 + 奈奎斯特角过剩" }),
																jsx.jsx("div", { className: "holmes-arch-desc", children: "在 224–256px DF40 视频换脸与 0.6× 降采样（153px）下，结合 228KB YuNet 椭圆轮廓梯度接缝、v30 双通道光学解耦无罪否决（cl_cos2_med + crcb_cos2_edge，RvR_RAW=0.011）与中值残差 2D FFT 奈奎斯特对角过剩 nyq_md，突破重压与降采样瓶颈。" }),
															],
														}),
													],
												}),
												jsx.jsxs("div", {
													className: "holmes-arch-shield-bar",
													children: [
														jsx.jsx("strong", { style: { color: "var(--holmes-ink)" }, children: "🛡️ 零捷径双盲控制与对抗攻击护栏：" }),
														"所有物理特征上线前均须通过三项零捷径检验（Real-vs-Real 视频源偏差 RvR_A < 0.12、人像源偏差 RvR_B < 0.12、DOCCI vs FFHQ 原图 PNG 偏差 < 0.14），并内置 ",
														jsx.jsx("strong", { style: { color: "var(--holmes-brass)" }, children: "JPEG Q≤64 DQT 头部探测护栏" }),
														"、",
														jsx.jsx("strong", { style: { color: "var(--holmes-brass)" }, children: "WebP VP8 2×2 正交重标定" }),
														"、",
														jsx.jsx("strong", { style: { color: "var(--holmes-brass)" }, children: "es_d21 高斯模糊切换" }),
														" 与 ",
														jsx.jsx("strong", { style: { color: "var(--holmes-brass)" }, children: "0.6× 降采样尺度自适应" }),
														"，确保 400 张密封盲测集与 4 项未知对抗攻击全面泛化。",
													],
												}),
											],
										}),
								],
							}),
						}),
				],
			});
		}

		function HolmesDemoGallery() {
			const [demos, setDemos] = React.useState([]);
			const [loadingId, setLoadingId] = React.useState(null);

			React.useEffect(() => {
				let alive = true;
				fetch("/__holmes/demos", { cache: "no-store" })
					.then((r) => (r.ok ? r.json() : null))
					.then((d) => {
						if (alive && d && Array.isArray(d.demos)) setDemos(d.demos);
					})
					.catch(() => {});
				return () => { alive = false; };
			}, []);

			const fallbackPrompts = [
				{
					id: "quick_1",
					badge: "AI 拟真人像",
					badge_tone: "crimson",
					title: "深度伪造 / 换脸取证",
					subtitle: "拖入任意人像图，自动核验双眼角膜高光、发际线接缝与皮肤噪声",
					prompt: "请调用 holmes_investigate 对我上传的图片做深度 AI 鉴伪与换脸取证分析：",
				},
				{
					id: "quick_2",
					badge: "海报与文字",
					badge_tone: "cyan",
					title: "TextPecker 文字笔画核验",
					subtitle: "一键区分真实商业海报 / 实拍招牌 vs AI 伪汉字与融化小字",
					prompt: "请调用 holmes_investigate 重点用 TextPecker 核验图中文字笔画与溯源元数据：",
				},
			];

			if (demos.length === 0) {
				return jsx.jsxs("div", {
					children: [
						jsx.jsxs("div", {
							className: "holmes-demos-header",
							children: [
								jsx.jsx("span", { children: "🔍 快速开始取证" }),
								jsx.jsx("span", { children: "直接拖拽或 Ctrl+V 粘贴任意图片即可开始" }),
							],
						}),
						jsx.jsx("div", {
							className: "holmes-demos-grid",
							children: fallbackPrompts.map((item) =>
								jsx.jsxs(
									"button",
									{
										type: "button",
										className: "holmes-demo-card",
										onClick: () => insertPromptIntoComposer(item.prompt),
										children: [
											jsx.jsxs("div", {
												className: "holmes-demo-body",
												children: [
													jsx.jsxs("div", {
														className: "holmes-demo-top",
														children: [
															jsx.jsx("span", { className: `holmes-demo-badge ${item.badge_tone}`, children: item.badge }),
															jsx.jsx("span", { className: "holmes-demo-title", children: item.title }),
														],
													}),
													jsx.jsx("span", { className: "holmes-demo-sub", children: item.subtitle }),
												],
											}),
										],
									},
									item.id
								)
							),
						}),
					],
				});
			}

			return jsx.jsxs("div", {
				"data-holmes-demos": "true",
				children: [
					jsx.jsxs("div", {
						className: "holmes-demos-header",
						children: [
							jsx.jsx("span", { children: "🗂️ 贝克街经典试测卷宗 · 点击一键装入原图并预设取证指令" }),
							jsx.jsx("span", { children: `${demos.length} 个精选案件` }),
						],
					}),
					jsx.jsx("div", {
						className: "holmes-demos-grid",
						children: demos.slice(0, 6).map((demo) =>
							jsx.jsxs(
								"button",
								{
									type: "button",
									className: "holmes-demo-card",
									disabled: loadingId === demo.id,
									onClick: async () => {
										setLoadingId(demo.id);
										try {
											await attachDemoCaseToComposer(demo);
										} finally {
											setLoadingId(null);
										}
									},
									children: [
										jsx.jsx("img", {
											className: "holmes-demo-thumb",
											src: demo.url,
											alt: demo.title,
											loading: "lazy",
										}),
										jsx.jsxs("div", {
											className: "holmes-demo-body",
											children: [
												jsx.jsxs("div", {
													className: "holmes-demo-top",
													children: [
														jsx.jsx("span", {
															className: `holmes-demo-badge ${demo.badge_tone || "cyan"}`,
															children: loadingId === demo.id ? "装入中..." : (demo.badge || "案件"),
														}),
														jsx.jsx("span", { className: "holmes-demo-title", children: demo.title }),
													],
												}),
												jsx.jsx("span", { className: "holmes-demo-sub", children: demo.subtitle }),
											],
										}),
									],
								},
								demo.id
							)
						),
					}),
				],
			});
		}

		function HeroBrandMark({ size }) {
			const [bodyHost, setBodyHost] = React.useState(null);
			const [footerHost, setFooterHost] = React.useState(null);

			React.useEffect(() => {
				let createdFooter = null;
				const attach = () => {
					const med = document.querySelector(".holmes-medallion-hero");
					const heroBody =
						document.querySelector(".pXSMma_body") ||
						med?.closest('[class*="_stack"], [class*="_root"]')?.querySelector('[class*="_body"]') ||
						document.querySelector('[data-conversation-content] [class*="_body"]');
					if (heroBody) setBodyHost(heroBody);
					const mountTarget =
						document.querySelector("[data-composer-seat] .uV2eYG_root") ||
						document.querySelector("[data-composer-seat] > div");
					if (mountTarget) {
						let holder = mountTarget.querySelector(".holmes-demos-host");
						if (!holder) {
							holder = document.createElement("div");
							holder.className = "holmes-demos-host";
							mountTarget.appendChild(holder);
							createdFooter = holder;
						}
						setFooterHost(holder);
					}
				};
				attach();
				const raf = requestAnimationFrame(attach);
				return () => {
					cancelAnimationFrame(raf);
					if (createdFooter && createdFooter.parentNode) {
						createdFooter.parentNode.removeChild(createdFooter);
					}
				};
			}, []);

			return jsx.jsxs(React.Fragment, {
				children: [
					jsx.jsx(HolmesMedallion, { size: size || 52, hero: true }),
					bodyHost ? ReactDOM.createPortal(jsx.jsx(HolmesHeroMeta, {}), bodyHost) : null,
					footerHost ? ReactDOM.createPortal(jsx.jsx(HolmesDemoGallery, {}), footerHost) : null,
				],
			});
		}

		// ── Animated SVG Semicircle Probability Gauge ────────────────────────────────
		function ForensicGauge({ fakeProb, color, label }) {
			const target = Math.max(0, Math.min(100, Number(fakeProb ?? 50)));
			const [animated, setAnimated] = React.useState(0);
			React.useEffect(() => {
				const raf = requestAnimationFrame(() => setAnimated(target));
				return () => cancelAnimationFrame(raf);
			}, [target]);

			const radius = 56;
			const halfCirc = Math.PI * radius;
			const offset = halfCirc * (1 - animated / 100);
			const angleRad = Math.PI * (1 - animated / 100);
			const nx = 76 + 44 * Math.cos(angleRad);
			const ny = 72 - 44 * Math.sin(angleRad);

			return jsx.jsxs("div", {
				className: "holmes-gauge-panel",
				children: [
					jsx.jsxs("svg", {
						viewBox: "0 0 152 84",
						width: 146,
						height: 80,
						children: [
							jsx.jsx("path", {
								d: "M 20 72 A 56 56 0 0 1 132 72",
								fill: "none",
								stroke: "rgba(148,163,184,0.22)",
								strokeWidth: 10,
								strokeLinecap: "round",
							}),
							jsx.jsx("path", {
								d: "M 20 72 A 56 56 0 0 1 132 72",
								fill: "none",
								stroke: color,
								strokeWidth: 10,
								strokeLinecap: "round",
								strokeDasharray: halfCirc.toFixed(1),
								strokeDashoffset: offset.toFixed(1),
								style: { transition: "stroke-dashoffset 0.75s cubic-bezier(0.22, 1, 0.36, 1)" },
							}),
							jsx.jsx("line", {
								x1: 76,
								y1: 72,
								x2: nx.toFixed(1),
								y2: ny.toFixed(1),
								stroke: "#f7d27c",
								strokeWidth: 2.5,
								strokeLinecap: "round",
							}),
							jsx.jsx("circle", { cx: 76, cy: 72, r: 4.2, fill: "#f7d27c" }),
							jsx.jsx("text", { x: 16, y: 82, fontSize: "9", fill: "#10b981", fontWeight: "700", children: "真" }),
							jsx.jsx("text", { x: 127, y: 82, fontSize: "9", fill: "#f43f5e", fontWeight: "700", children: "假" }),
						],
					}),
					jsx.jsx("div", { className: "holmes-gauge-num", style: { color }, children: `${target}%` }),
					jsx.jsx("div", { className: "holmes-gauge-sub", children: label || "AI 伪造概率" }),
				],
			});
		}

		// ── Custom Forensic Verdict Card (`tool.call.toolview`, key: holmes_investigate)
		function collectSubCallsFlat(subCalls, acc = []) {
			if (!Array.isArray(subCalls)) return acc;
			for (const sc of subCalls) {
				if (!sc) continue;
				acc.push(sc);
				if (Array.isArray(sc.subCalls) && sc.subCalls.length > 0) {
					collectSubCallsFlat(sc.subCalls, acc);
				}
			}
			return acc;
		}

		function ForensicVerdictCard(props) {
			const { phase, block, callId, inspect, sessionId } = props;
			const { bus, store } = ensureHolmesRuntime();
			const [debateOpen, setDebateOpen] = React.useState(false);
			const [exporting, setExporting] = React.useState(false);
			const [elapsedLive, setElapsedLive] = React.useState(0);
			const announcedRef = React.useRef(false);

			const isRunning = phase === "preparing" || phase === "start";
			const report = React.useMemo(
				() => (phase === "result" ? parseHolmesReportFromContent(block?.content) : null),
				[phase, block?.content]
			);

			const flatSubs = React.useMemo(() => collectSubCallsFlat(block?.subCalls || []), [block?.subCalls]);

			// Live elapsed ticker while running
			React.useEffect(() => {
				if (!isRunning) return;
				const startTs = Date.now();
				const timer = setInterval(() => {
					setElapsedLive(Math.floor((Date.now() - startTs) / 1000));
				}, 500);
				return () => clearInterval(timer);
			}, [isRunning]);

			// Drive Mascot in real-time from active sub-tool calls!
			React.useEffect(() => {
				if (!isRunning) return;
				let activeToolName = null;
				for (let i = flatSubs.length - 1; i >= 0; i--) {
					const s = flatSubs[i];
					if (s && s.kind !== "tool-result") {
						activeToolName = s.name;
						break;
					}
				}
				if (activeToolName && activeToolName !== "holmes_reasoning" && !activeToolName.startsWith("stage_")) {
					bus.emit("mascot:live", {
						state: "tool_calling",
						tool: activeToolName,
						statusText: TOOL_LIVE_LABELS[activeToolName] || `正在执行 ${activeToolName}...`,
					});
				} else {
					bus.emit("mascot:live", {
						state: "thinking",
						tool: activeToolName || "thinking",
						statusText: TOOL_LIVE_LABELS[activeToolName] || "福尔摩斯正在审视全图与像素疑点...",
					});
				}
			}, [isRunning, flatSubs, bus]);

			// Store settled report & trigger mascot verdict reaction once for fresh results
			React.useEffect(() => {
				if (phase !== "result" || !report) return;
				store.upsertReport(report, { callId, sessionId, makeActive: true });
				if (!announcedRef.current) {
					announcedRef.current = true;
					const resultAgeMs = block?.time ? Date.now() - Number(block.time) : 0;
					if (resultAgeMs < 45000) {
						const vm = verdictVisualMeta(report.verdict, report.fake_prob);
						bus.emit("mascot:verdict", {
							state: vm.mascotState,
							verdict: report.verdict,
							fakeProb: report.fake_prob,
							statusText: `${vm.stamp} (${report.fake_prob}%)`,
							speech: report.summary || `${vm.label}（伪造概率 ${report.fake_prob}%）`,
						});
					}
				}
			}, [phase, report, callId, sessionId, block?.time, store, bus]);

			// ── Running View ────────────────────────────────────────────────────────
			if (isRunning) {
				const visibleSubs = flatSubs.filter((s) => s.name !== "holmes_reasoning").slice(-6);
				return jsx.jsxs("div", {
					className: "holmes-card",
					"data-holmes-verdict": "running",
					children: [
						jsx.jsxs("div", {
							className: "holmes-card-head",
							children: [
								jsx.jsxs("div", {
									className: "holmes-card-brand",
									children: [
										jsx.jsx("span", { className: "holmes-step-dot running" }),
										"Holmes 221B 像素级取证引擎运行中...",
									],
								}),
								jsx.jsx("span", { className: "holmes-meta-pill", children: `已用时 ${elapsedLive}s` }),
							],
						}),
						jsx.jsxs("div", {
							className: "holmes-card-body",
							children: [
								jsx.jsx("div", {
									className: "holmes-running-steps",
									children:
										visibleSubs.length > 0
											? visibleSubs.map((s, i) => {
													const done = s.kind === "tool-result";
													const err = done && s.isError;
													return jsx.jsxs(
														"div",
														{
															className: "holmes-step-row",
															children: [
																jsx.jsx("span", {
																	className: `holmes-step-dot ${err ? "error" : (done ? "done" : "running")}`,
																}),
																jsx.jsx("span", {
																	style: { fontWeight: done ? 500 : 700 },
																	children: TOOL_LIVE_LABELS[s.name] || TOOL_SHORT_NAMES[s.name] || s.name,
																}),
															],
														},
														s.callId || i
													);
												})
											: jsx.jsxs("div", {
													className: "holmes-step-row",
													children: [
														jsx.jsx("span", { className: "holmes-step-dot running" }),
														"正在加载原图并启动 Turn-0 隐式溯源 / 水印检测...",
													],
												}),
								}),
							],
						}),
					],
				});
			}

			// ── Error or Unparsed Fallback View ─────────────────────────────────────
			if (block?.isError || !report) {
				const errTxt = (block?.content || [])
					.filter((c) => c && c.type === "text")
					.map((c) => c.text)
					.join("\n")
					.slice(0, 600);
				return jsx.jsxs("div", {
					className: "holmes-card",
					children: [
						jsx.jsxs("div", {
							className: "holmes-card-head",
							children: [
								jsx.jsx("div", { className: "holmes-card-brand", style: { color: "#f43f5e" }, children: "Holmes 取证异常" }),
								inspect && jsx.jsx("button", { type: "button", className: "holmes-btn", onClick: inspect, children: "查看轨迹" }),
							],
						}),
						jsx.jsx("div", {
							className: "holmes-card-body",
							children: jsx.jsx("pre", {
								style: { margin: 0, whiteSpace: "pre-wrap", fontSize: 12, color: "var(--holmes-ink-soft)" },
								children: errTxt || "未能解析结构化取证报告。",
							}),
						}),
					],
				});
			}

			// ── Settled Forensic Verdict Card ───────────────────────────────────────
			const vm = verdictVisualMeta(report.verdict, report.fake_prob);
			const tm = tierMeta(report.evidence_tier);
			const meta = report.prefill?.metadata || {};
			const cp = meta.compression_profile || {};
			const optPhys = report.prefill?.optical_physics || {};
			const vpPre = report.prefill?.visual_probe || {};
			const vlmProbVal = report.vlm_fake_prob;
			const physProbVal = report.physics_fake_prob ?? optPhys.physics_anomaly_prob ?? null;
			const vpProbVal = report.visual_probe_prob ?? vpPre.probe_prob ?? null;
			const vpPerModel = report.visual_probe_per_model ?? vpPre.per_model_prob ?? null;
			const vpSubtypeCn = report.visual_probe_subtype_cn ?? vpPre.predicted_subtype_cn ?? "";
			const optProbVal = report.optical_coupling_prob ?? optPhys.optical_coupling_prob ?? null;
			const vaeProbVal = report.vae_rolloff_prob ?? optPhys.vae_rolloff_prob ?? null;
			const plvProbVal = report.plv16_prob ?? optPhys.plv16_prob ?? null;
			const physFlags = Array.isArray(report.physics_flags) && report.physics_flags.length
				? report.physics_flags
				: (Array.isArray(optPhys.physics_flags) ? optPhys.physics_flags : []);
			const regimeKey = report.regime || optPhys.regime || "high_res_photo";
			const regimeLabel = REGIME_LABELS[regimeKey] || "标准取证模式";
			const hypLabel = HYPOTHESIS_LABELS[report.winning_hypothesis] || "视觉语义 + SRM-KV/小波/VAE 正交校准";
			const artifacts = Array.isArray(report.artifacts) ? report.artifacts : [];
			const pros = Array.isArray(report.prosecutor_claims) ? report.prosecutor_claims : [];
			const defs = Array.isArray(report.defender_rebuttal) ? report.defender_rebuttal : [];
			const audit = Array.isArray(report.claim_audit) ? report.claim_audit : [];

			return jsx.jsxs("div", {
				className: "holmes-card",
				"data-holmes-verdict": report.verdict,
				children: [
					jsx.jsxs("div", {
						className: "holmes-card-head",
						children: [
							jsx.jsxs("div", {
								className: "holmes-card-brand",
								children: [
									jsx.jsx("span", { style: { fontSize: 15 }, children: "🔎" }),
									"Holmes 221B 鉴真裁决卡片",
								],
							}),
							jsx.jsxs("div", {
								className: "holmes-pill-row",
								children: [
									jsx.jsx("span", { className: "holmes-meta-pill", children: `Q${cp.q_est ?? "?"}` }),
									jsx.jsx("span", {
										className: "holmes-meta-pill",
										children: meta.provenance_status === "DEFINITE_AI_PROVENANCE"
											? "✓ 命中隐式 AI 溯源"
											: (meta.provenance_status === "LOCAL_AI_EDIT_PROVENANCE" ? "✓ 局部 AI 编辑溯源" : "无隐式溯源"),
									}),
									jsx.jsx("span", { className: "holmes-meta-pill", children: `${report.tool_call_count ?? 0} 次取证工具` }),
									jsx.jsx("span", { className: "holmes-meta-pill", children: `${report.elapsed_sec ?? "-"}s` }),
								],
							}),
						],
					}),
					jsx.jsxs("div", {
						className: "holmes-card-body",
						children: [
							// Row 1: Gauge + Verdict Summary + Surviving Evidence
							jsx.jsxs("div", {
								className: "holmes-verdict-row",
								children: [
									jsx.jsx(ForensicGauge, { fakeProb: report.fake_prob, color: vm.color, label: vm.en }),
									jsx.jsxs("div", {
										className: "holmes-verdict-info",
										children: [
											jsx.jsxs("div", {
												className: "holmes-pill-row",
												children: [
													jsx.jsx("span", {
														className: "holmes-verdict-pill",
														style: { color: vm.color, background: vm.bg, border: `1px solid ${vm.border}` },
														children: vm.label,
													}),
													report.evidence_tier && report.evidence_tier !== "NONE"
														? jsx.jsx("span", {
																className: "holmes-meta-pill",
																style: { color: tm.color, background: tm.bg, borderColor: tm.border },
																children: tm.label,
															})
														: jsx.jsx("span", {
																className: "holmes-meta-pill",
																style: { color: "#e5a93c", background: "rgba(229,169,60,0.12)", borderColor: "rgba(229,169,60,0.36)" },
																children: regimeLabel,
															}),
													report.heavy_jpeg_gated &&
														jsx.jsx("span", {
															className: "holmes-meta-pill",
															style: { color: "#fbbf24", background: "rgba(251,191,36,0.14)", borderColor: "rgba(251,191,36,0.45)" },
															children: "🛡️ 抗重压门控保护 (Q≤64)",
														}),
													report.winning_hypothesis === "MID_PORTRAIT_BLUR_SHIELD" &&
														jsx.jsx("span", {
															className: "holmes-meta-pill",
															style: { color: "#38bdf8", background: "rgba(56,189,248,0.14)", borderColor: "rgba(56,189,248,0.45)" },
															children: "🛡️ 抗高斯模糊自适应护栏",
														}),
													report.webp_deblock_compensated &&
														jsx.jsx("span", {
															className: "holmes-meta-pill",
															style: { color: "#38bdf8", background: "rgba(56,189,248,0.12)", borderColor: "rgba(56,189,248,0.42)" },
															children: "🛡️ WebP VP8 滤波补偿",
														}),
													report.pass2?.triggered &&
														jsx.jsx("span", {
															className: "holmes-meta-pill",
															style: { color: "#38bdf8", borderColor: "rgba(56,189,248,0.4)" },
															children: `3视角中位数仲裁 ${report.pass2.p1_prob}%→${report.pass2.p2_prob}%`,
														}),
												],
											}),
											jsx.jsx("p", { className: "holmes-summary-text", children: report.summary || vm.label }),
											Array.isArray(report.key_evidence) && report.key_evidence.length > 0 &&
												jsx.jsx("ul", {
													className: "holmes-ev-ul",
													children: report.key_evidence.slice(0, 5).map((ev, idx) =>
														jsx.jsx("li", { children: ev }, idx)
													),
												}),
										],
									}),
								],
							}),

							// Row 1.5: 4-Track Orthogonal Forensic Telemetry (MLLM Parallel Dual-View + Pure-CPU Optical/VAE Physics + Dual-Encoder Effort Visual Probe + Bayesian Log-Odds)
							(vlmProbVal != null || physProbVal != null || vpProbVal != null) &&
								jsx.jsxs("div", {
									className: "holmes-telem-box",
									children: [
										jsx.jsxs("div", {
											style: { display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, flexWrap: "wrap", fontSize: 11.5, color: "var(--holmes-ink-muted)" },
											children: [
												jsx.jsx("span", { style: { fontWeight: 700, color: "var(--holmes-cyan)", letterSpacing: "0.02em" }, children: "⚡ 四轨正交取证遥测（零私有模型 · 纯 CPU 物理 + 开源 Effort 探针 + 贝叶斯融合）" }),
												jsx.jsx("span", { style: { color: "var(--holmes-brass)", fontWeight: 600 }, children: regimeLabel }),
											],
										}),
										jsx.jsxs("div", {
											style: { display: "grid", gridTemplateColumns: "repeat(auto-fit, minmax(170px, 1fr))", gap: 8 },
											children: [
												vlmProbVal != null &&
													jsx.jsxs("div", {
														className: "holmes-telem-cell",
														children: [
															jsx.jsxs("div", {
																style: { display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--holmes-ink-muted)", marginBottom: 4 },
																children: [
																	jsx.jsx("span", { children: "Track-1 MLLM 双视角视觉" }),
																	jsx.jsx("strong", { style: { color: "var(--holmes-ink)" }, children: `${vlmProbVal}%` }),
																],
															}),
															jsx.jsx("div", {
																style: { height: 5, borderRadius: 99, background: "rgba(128,128,128,0.18)", overflow: "hidden" },
																children: jsx.jsx("div", {
																	style: {
																		width: `${Math.max(2, Math.min(100, Number(vlmProbVal)))}%`,
																		height: "100%",
																		background: Number(vlmProbVal) >= 50 ? "#f43f5e" : "#10b981",
																	},
																}),
															}),
															report.p1a_holistic_prob != null && report.p1b_detail_prob != null &&
																jsx.jsx("div", {
																	style: { fontSize: 10.5, color: "var(--holmes-ink-muted)", marginTop: 4 },
																	children: `全局 ${report.p1a_holistic_prob}% ∥ 1:1 细节 ${report.p1b_detail_prob}%${report.p3_borderline_triggered && report.p3_borderline_prob != null ? ` · 边界深审 P3 ${report.p3_borderline_prob}%` : (report.p1a_effort === "medium" ? " · 深度人像推理" : "")}`,
																}),
														],
													}),
												physProbVal != null &&
													jsx.jsxs("div", {
														className: "holmes-telem-cell",
														children: [
															jsx.jsxs("div", {
																style: { display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--holmes-ink-muted)", marginBottom: 4 },
																children: [
																	jsx.jsx("span", { children: "Track-2 纯 CPU 光学/相位物理" }),
																	jsx.jsx("strong", { style: { color: "var(--holmes-cyan)" }, children: `${physProbVal}%` }),
																],
															}),
															jsx.jsx("div", {
																style: { height: 5, borderRadius: 99, background: "rgba(128,128,128,0.18)", overflow: "hidden" },
																children: jsx.jsx("div", {
																	style: {
																		width: `${Math.max(2, Math.min(100, Number(physProbVal)))}%`,
																		height: "100%",
																		background: Number(physProbVal) >= 50 ? "#f59e0b" : "#38bdf8",
																	},
																}),
															}),
															optProbVal != null && vaeProbVal != null && regimeKey === "high_res_photo" &&
																jsx.jsx("div", {
																	style: { fontSize: 10.5, color: "var(--holmes-ink-muted)", marginTop: 4 },
																	children: `Bayer ${optProbVal}% · Mirror-VAE ${vaeProbVal}%${plvProbVal != null ? ` · PLV16 ${plvProbVal}%` : ""}`,
																}),
															optProbVal != null && vaeProbVal != null && regimeKey === "low_res_video_or_crop" &&
																jsx.jsx("div", {
																	style: { fontSize: 10.5, color: "var(--holmes-ink-muted)", marginTop: 4 },
																	children: `GAN/FaceXRay ${optProbVal}% · Avatar ${vaeProbVal}%`,
																}),
															regimeKey === "mid_res_portrait" &&
																jsx.jsx("div", {
																	style: { fontSize: 10.5, color: "var(--holmes-ink-muted)", marginTop: 4 },
																	children: `Core-5 ${physProbVal}%${optPhys.metrics?.es_d21 != null ? ` · 锐边比 ${Number(optPhys.metrics.es_d21).toFixed(2)}` : ""}${optPhys.metrics?.fb_lp_diff != null ? ` · 面背反差 ${Number(optPhys.metrics.fb_lp_diff) >= 0 ? "+" : ""}${Number(optPhys.metrics.fb_lp_diff).toFixed(2)}` : ""}`,
																}),
														],
													}),
												vpProbVal != null &&
													jsx.jsxs("div", {
														className: "holmes-telem-cell",
														children: [
															jsx.jsxs("div", {
																style: { display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--holmes-ink-muted)", marginBottom: 4 },
																children: [
																	jsx.jsx("span", { children: "Track-3 Effort 纯 CPU 视觉探针" }),
																	jsx.jsx("strong", { style: { color: "#a78bfa" }, children: `${vpProbVal}%` }),
																],
															}),
															jsx.jsx("div", {
																style: { height: 5, borderRadius: 99, background: "rgba(128,128,128,0.18)", overflow: "hidden" },
																children: jsx.jsx("div", {
																	style: {
																		width: `${Math.max(2, Math.min(100, Number(vpProbVal)))}%`,
																		height: "100%",
																		background: Number(vpProbVal) >= 50 ? "#a78bfa" : "#34d399",
																	},
																}),
															}),
															jsx.jsx("div", {
																style: { fontSize: 10.5, color: "var(--holmes-ink-muted)", marginTop: 4 },
																children: `${vpPerModel && typeof vpPerModel === "object" ? Object.entries(vpPerModel).map(([k, v]) => `${k} ${v}%`).join(" · ") : "CLIP-L/336 + DINOv2-L/392"}${vpSubtypeCn ? ` · ${vpSubtypeCn}` : ""}`,
															}),
														],
													}),
												jsx.jsxs("div", {
													className: "holmes-telem-cell",
													style: { borderColor: "var(--holmes-border-strong)" },
													children: [
														jsx.jsxs("div", {
															style: { display: "flex", justifyContent: "space-between", fontSize: 11, color: "var(--holmes-brass)", marginBottom: 4 },
															children: [
																jsx.jsx("span", { children: "Track-4 贝叶斯正交融合" }),
																jsx.jsx("strong", { style: { color: vm.color }, children: `${report.fake_prob}%` }),
															],
														}),
														jsx.jsx("div", {
															style: { height: 5, borderRadius: 99, background: "rgba(128,128,128,0.18)", overflow: "hidden" },
															children: jsx.jsx("div", {
																style: {
																	width: `${Math.max(2, Math.min(100, Number(report.fake_prob)))}%`,
																	height: "100%",
																	background: vm.color,
																},
															}),
														}),
														jsx.jsx("div", {
															style: { fontSize: 10.5, color: "var(--holmes-brass)", marginTop: 4 },
															children: hypLabel,
														}),
													],
												}),
											],
										}),
										physFlags.length > 0 &&
											jsx.jsx("div", {
												style: { display: "flex", flexWrap: "wrap", gap: 6, marginTop: 2 },
												children: physFlags.slice(0, 4).map((fl, i) =>
													jsx.jsx(
														"span",
														{
															className: "holmes-meta-pill",
															style: { fontSize: 10.5, color: "#7dd3fc", background: "rgba(56,189,248,0.10)", borderColor: "rgba(56,189,248,0.34)" },
															children: fl,
														},
														i
													)
												),
											}),
									],
								}),

							// Row 2: Collapsible Inline Prosecutor vs Defender Debate + Pass2 Audit
							(pros.length > 0 || defs.length > 0 || audit.length > 0) &&
								jsx.jsxs("div", {
									children: [
										jsx.jsxs("button", {
											type: "button",
											className: "holmes-debate-toggle",
											onClick: () => setDebateOpen((v) => !v),
											children: [
												jsx.jsx("span", {
													children: `⚖️ Inline 控辩对抗记录（控方 ${pros.length} 条 vs 辩方 ${defs.length} 条${audit.length ? ` · 盲审核验 ${audit.length} 条` : ""}）`,
												}),
												jsx.jsx("span", { children: debateOpen ? "收起 ▲" : "展开 ▼" }),
											],
										}),
										debateOpen &&
											jsx.jsxs("div", {
												className: "holmes-debate-grid",
												children: [
													jsx.jsxs("div", {
														className: "holmes-debate-box pros",
														children: [
															jsx.jsx("h5", { style: { color: "#fb7185" }, children: "控方指控 · 疑似伪造破绽" }),
															jsx.jsx("ul", {
																children: pros.length
																	? pros.map((c, i) => jsx.jsx("li", { children: c }, i))
																	: jsx.jsx("li", { children: "控方未发现明显像素或物理破绽" }),
															}),
														],
													}),
													jsx.jsxs("div", {
														className: "holmes-debate-box def",
														children: [
															jsx.jsx("h5", { style: { color: "#34d399" }, children: "辩方反驳 · 实拍/美颜/压缩解释" }),
															jsx.jsx("ul", {
																children: defs.length
																	? defs.map((c, i) => jsx.jsx("li", { children: c }, i))
																	: jsx.jsx("li", { children: "无充分真实拍摄/压缩豁免理由" }),
															}),
														],
													}),
												],
											}),
									],
								}),

							// Row 3: Visual Evidence Filmstrip (clickable -> Fullscreen Lightbox!)
							artifacts.length > 0 &&
								jsx.jsxs("div", {
									className: "holmes-filmstrip-wrap",
									children: [
										jsx.jsxs("div", {
											className: "holmes-filmstrip-label",
											children: [
												jsx.jsx("span", { children: `🔬 1:1 视觉证物切片 (${artifacts.length} 张 · 点击全屏放大/原图对比)` }),
											],
										}),
										jsx.jsx("div", {
											className: "holmes-filmstrip",
											children: artifacts.map((art, idx) =>
												jsx.jsxs(
													"button",
													{
														type: "button",
														className: "holmes-thumb-btn",
														onClick: () => store.openLightbox(report, idx),
														title: art.hint || art.file,
														children: [
															jsx.jsx("img", { src: art.url, alt: art.file, loading: "lazy" }),
															jsx.jsx("div", {
																className: "holmes-thumb-cap",
																children: TOOL_SHORT_NAMES[art.tool] || art.tool || art.file,
															}),
														],
													},
													art.file || idx
												)
											),
										}),
									],
								}),

							// Row 4: Action Strip inside Card
							jsx.jsxs("div", {
								className: "holmes-action-strip",
								children: [
									jsx.jsx("button", {
										type: "button",
										className: "holmes-btn",
										disabled: exporting,
										onClick: async () => {
											setExporting(true);
											try {
												await exportForensicDossierHtml(report);
											} finally {
												setExporting(false);
											}
										},
										children: exporting ? "⏳ 正在打包鉴定书..." : "📄 导出《福尔摩斯鉴真鉴定书》",
									}),
									jsx.jsx("button", {
										type: "button",
										className: "holmes-btn holmes-btn-cyan",
										onClick: () => openHolmesCaseboard(report),
										children: "🗂️ 打开案件卷宗",
									}),
									artifacts.length > 0 &&
										jsx.jsx("button", {
											type: "button",
											className: "holmes-btn",
											onClick: () => store.openLightbox(report, 0),
											children: "🔍 1:1 全屏比对",
										}),
									inspect &&
										jsx.jsx("button", {
											type: "button",
											className: "holmes-btn",
											onClick: inspect,
											children: "🧭 完整轨迹",
										}),
								],
							}),
						],
					}),
				],
			});
		}

		// ── Post-Verdict Action Strip (`conversation.chat.turnTail`) ─────────────────
		function HolmesTurnTail(props) {
			const store = useHolmesStore();
			const [exporting, setExporting] = React.useState(false);
			const st = store.getState();
			const runId = (props.sessionId && st.sessionLatestRunId[props.sessionId]) || null;
			const report = runId ? st.reportsByRunId[runId] : null;

			// Show only when this session has an active Holmes investigation report and only on the matching latest turn
			const latestTurnRef = React.useRef({});
			const turnIndex = props.turn?.index ?? props.seq ?? 0;
			if (props.sessionId && turnIndex > (latestTurnRef.current[props.sessionId] ?? -1)) {
				latestTurnRef.current[props.sessionId] = turnIndex;
			}
			if (!report) return null;
			if (props.sessionId && turnIndex < (latestTurnRef.current[props.sessionId] ?? 0)) return null;

			const vm = verdictVisualMeta(report.verdict, report.fake_prob);

			return jsx.jsxs("div", {
				className: "holmes-turntail",
				children: [
					jsx.jsxs("div", {
						style: { display: "flex", alignItems: "center", gap: 8, fontSize: 12, fontWeight: 650 },
						children: [
							jsx.jsx("span", { style: { color: vm.color }, children: `● ${vm.label} (${report.fake_prob}%)` }),
							jsx.jsx("span", { style: { color: "var(--holmes-ink-muted)" }, children: `卷宗 #${String(report.run_id).slice(-6)}` }),
						],
					}),
					jsx.jsxs("div", {
						style: { display: "flex", gap: 8, flexWrap: "wrap" },
						children: [
							jsx.jsx("button", {
								type: "button",
								className: "holmes-btn",
								disabled: exporting,
								onClick: async () => {
									setExporting(true);
									try {
										await exportForensicDossierHtml(report);
									} finally {
										setExporting(false);
									}
								},
								children: exporting ? "⏳ 导出中..." : "📄 导出《福尔摩斯鉴真鉴定书》",
							}),
							jsx.jsx("button", {
								type: "button",
								className: "holmes-btn holmes-btn-cyan",
								onClick: () => openHolmesCaseboard(report),
								children: "🗂️ 打开案件卷宗",
							}),
						],
					}),
				],
			});
		}

		// ── Fullscreen Forensic Lightbox Modal (inside shell.overlay) ────────────────
		function ForensicLightbox() {
			const store = useHolmesStore();
			const lb = store.getState().lightbox;
			const [zoom, setZoom] = React.useState(1);
			const [compare, setCompare] = React.useState(false);

			React.useEffect(() => {
				setZoom(1);
			}, [lb?.index, lb?.report?.run_id]);

			React.useEffect(() => {
				if (!lb) return;
				const onKey = (e) => {
					if (e.key === "Escape") store.closeLightbox();
					const arts = lb.report?.artifacts || [];
					if (e.key === "ArrowRight" && arts.length > 1) {
						store.openLightbox(lb.report, (lb.index + 1) % arts.length);
					} else if (e.key === "ArrowLeft" && arts.length > 1) {
						store.openLightbox(lb.report, (lb.index - 1 + arts.length) % arts.length);
					}
				};
				window.addEventListener("keydown", onKey);
				return () => window.removeEventListener("keydown", onKey);
			}, [lb, store]);

			if (!lb || !lb.report) return null;
			const arts = Array.isArray(lb.report.artifacts) ? lb.report.artifacts : [];
			const cur = arts[lb.index] || { url: lb.report.image_url, file: lb.report.image_name || "original", hint: "待检测原图", tool: "input" };

			return jsx.jsxs("div", {
				className: "holmes-lightbox-backdrop",
				role: "dialog",
				"aria-label": "福尔摩斯 1:1 证物高清灯箱",
				onClick: (e) => {
					if (e.target === e.currentTarget) store.closeLightbox();
				},
				children: [
					jsx.jsxs("div", {
						className: "holmes-lightbox-bar",
						children: [
							jsx.jsxs("div", {
								style: { display: "flex", flexDirection: "column", gap: 2, minWidth: 0 },
								children: [
									jsx.jsx("strong", {
										style: { color: "#f7d27c", fontSize: 14 },
										children: `🔬 ${TOOL_SHORT_NAMES[cur.tool] || cur.tool || "高清证物"} (${lb.index + 1}/${Math.max(1, arts.length)})`,
									}),
									jsx.jsx("span", {
										style: { fontSize: 12, color: "#9aa4b8", overflow: "hidden", textOverflow: "ellipsis", whiteSpace: "nowrap" },
										children: cur.hint || cur.file,
									}),
								],
							}),
							jsx.jsxs("div", {
								style: { display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" },
								children: [
									[1, 1.8, 2.6].map((z) =>
										jsx.jsx(
											"button",
											{
												type: "button",
												className: "holmes-btn",
												style: zoom === z ? { background: "rgba(229,169,60,0.34)", borderColor: "#f7d27c" } : undefined,
												onClick: () => setZoom(z),
												children: `${z}x`,
											},
											z
										)
									),
									lb.report.image_url &&
										jsx.jsx("button", {
											type: "button",
											className: "holmes-btn holmes-btn-cyan",
											onClick: () => setCompare((v) => !v),
											children: compare ? "单图聚焦" : "◫ 并排对比原图",
										}),
									arts.length > 1 &&
										jsx.jsx("button", {
											type: "button",
											className: "holmes-btn",
											onClick: () => store.openLightbox(lb.report, (lb.index - 1 + arts.length) % arts.length),
											children: "← 上一张",
										}),
									arts.length > 1 &&
										jsx.jsx("button", {
											type: "button",
											className: "holmes-btn",
											onClick: () => store.openLightbox(lb.report, (lb.index + 1) % arts.length),
											children: "下一张 →",
										}),
									jsx.jsx("button", {
										type: "button",
										className: "holmes-btn",
										onClick: () => store.closeLightbox(),
										children: "✕ 关闭",
									}),
								],
							}),
						],
					}),
					jsx.jsxs("div", {
						className: "holmes-lightbox-stage",
						children: [
							compare && lb.report.image_url &&
								jsx.jsxs("div", {
									className: "holmes-lightbox-pane",
									children: [
										jsx.jsx("div", { style: { fontSize: 11.5, color: "#9aa4b8", marginBottom: 8 }, children: "待检测原图" }),
										jsx.jsx("img", { src: lb.report.image_url, alt: "original", style: { transform: `scale(${zoom})` } }),
									],
								}),
							jsx.jsxs("div", {
								className: "holmes-lightbox-pane",
								children: [
									jsx.jsx("div", { style: { fontSize: 11.5, color: "#f7d27c", marginBottom: 8 }, children: cur.hint || cur.file }),
									jsx.jsx("img", { src: cur.url, alt: cur.file, style: { transform: `scale(${zoom})` } }),
								],
							}),
						],
					}),
				],
			});
		}

		// ── Animated SVG FX Backdrop for Detective Holmes Mascot ─────────────────────
		function MascotSvgFx({ state }) {
			if (state === "thinking") {
				return jsx.jsxs("svg", {
					className: "holmes-mascot-fx",
					viewBox: "0 0 160 172",
					children: [
						jsx.jsx("circle", {
							cx: 80,
							cy: 90,
							r: 62,
							fill: "none",
							stroke: "rgba(229,169,60,0.38)",
							strokeWidth: 1.5,
							strokeDasharray: "8 6",
							style: { transformOrigin: "80px 90px", animation: "holmesSpinSlow 14s linear infinite" },
						}),
						jsx.jsx("circle", {
							cx: 80,
							cy: 90,
							r: 50,
							fill: "none",
							stroke: "rgba(247,210,124,0.28)",
							strokeWidth: 1,
							strokeDasharray: "4 8",
							style: { transformOrigin: "80px 90px", animation: "holmesSpinReverse 9s linear infinite" },
						}),
						jsx.jsx("circle", { cx: 128, cy: 36, r: 5, fill: "#f7d27c", style: { animation: "holmesPulseGlow 1.6s ease-in-out infinite" } }),
					],
				});
			}
			if (state === "tool_calling") {
				return jsx.jsxs("svg", {
					className: "holmes-mascot-fx",
					viewBox: "0 0 160 172",
					children: [
						jsx.jsx("circle", {
							cx: 80,
							cy: 92,
							r: 64,
							fill: "rgba(56,189,248,0.06)",
							stroke: "rgba(56,189,248,0.45)",
							strokeWidth: 1.5,
							strokeDasharray: "12 6",
							style: { transformOrigin: "80px 92px", animation: "holmesSpinSlow 8s linear infinite" },
						}),
						jsx.jsx("line", { x1: 18, y1: 92, x2: 142, y2: 92, stroke: "rgba(56,189,248,0.25)", strokeWidth: 1 }),
						jsx.jsx("line", { x1: 80, y1: 28, x2: 80, y2: 156, stroke: "rgba(56,189,248,0.25)", strokeWidth: 1 }),
					],
				});
			}
			if (state === "verdict_fake") {
				return jsx.jsxs("svg", {
					className: "holmes-mascot-fx",
					viewBox: "0 0 160 172",
					children: [
						jsx.jsx("circle", {
							cx: 80,
							cy: 92,
							r: 64,
							fill: "rgba(244,63,94,0.12)",
							stroke: "rgba(244,63,94,0.55)",
							strokeWidth: 2,
							style: { animation: "holmesPulseGlow 1.4s ease-in-out infinite" },
						}),
					],
				});
			}
			if (state === "verdict_real") {
				return jsx.jsxs("svg", {
					className: "holmes-mascot-fx",
					viewBox: "0 0 160 172",
					children: [
						jsx.jsx("circle", {
							cx: 80,
							cy: 92,
							r: 62,
							fill: "rgba(16,185,129,0.10)",
							stroke: "rgba(16,185,129,0.52)",
							strokeWidth: 1.8,
							strokeDasharray: "6 4",
							style: { transformOrigin: "80px 92px", animation: "holmesSpinSlow 18s linear infinite" },
						}),
					],
				});
			}
			// idle or uncertain: floating golden Baker Street dust motes
			return jsx.jsxs("svg", {
				className: "holmes-mascot-fx",
				viewBox: "0 0 160 172",
				children: [
					jsx.jsx("circle", { cx: 26, cy: 48, r: 2.2, fill: "#f7d27c", style: { animation: "holmesDustDrift 4.2s ease-in-out infinite" } }),
					jsx.jsx("circle", { cx: 134, cy: 62, r: 1.8, fill: "#38bdf8", style: { animation: "holmesDustDrift 3.6s ease-in-out 0.8s infinite" } }),
					jsx.jsx("circle", { cx: 34, cy: 124, r: 2.0, fill: "#e5a93c", style: { animation: "holmesDustDrift 4.8s ease-in-out 1.4s infinite" } }),
					jsx.jsx("circle", { cx: 126, cy: 118, r: 2.4, fill: "#f7d27c", style: { animation: "holmesDustDrift 3.9s ease-in-out 0.4s infinite" } }),
				],
			});
		}

		// ── Animated Anime Detective Holmes Mascot Widget (`shell.overlay`) ──────────
		function HolmesMascotOverlay(props) {
			const { bus } = ensureHolmesRuntime();
			const safeSessions = typeof props.useSessions === "function" ? props.useSessions((s) => s?.selectedId) : undefined;
			const safeRunning = typeof props.useSessionStatus === "function"
				? props.useSessionStatus((map) => (safeSessions && map?.get ? Boolean(map.get(safeSessions)?.running) : false))
				: false;

			const [collapsed, setCollapsed] = React.useState(() => {
				try { return localStorage.getItem("holmes_mascot_collapsed") === "1"; } catch (_) { return false; }
			});
			const [pos, setPos] = React.useState(() => {
				try {
					const raw = JSON.parse(localStorage.getItem("holmes_mascot_pos") || "null");
					if (raw && typeof raw.right === "number" && typeof raw.bottom === "number") return raw;
				} catch (_) {}
				return { right: 22, bottom: 24 };
			});
			const [liveState, setLiveState] = React.useState("idle");
			const [demoOverride, setDemoOverride] = React.useState(null);
			const [statusText, setStatusText] = React.useState("221B 待命中");
			const [speech, setSpeech] = React.useState("");
			const [hiddenByDialog, setHiddenByDialog] = React.useState(false);
			const [isDarkTheme, setIsDarkTheme] = React.useState(() => {
				try {
					const saved = localStorage.getItem("holmes_theme_pref");
					if (saved === "light") return false;
					if (saved === "dark") return true;
				} catch (_) {}
				return true;
			});

			const toggleThemeMode = () => {
				setIsDarkTheme((prev) => {
					const nextDark = !prev;
					const mode = nextDark ? "dark" : "light";
					try { localStorage.setItem("holmes_theme_pref", mode); } catch (_) {}
					applyHolmesThemeMode(mode);
					return nextDark;
				});
			};

			const speechTimerRef = React.useRef(null);
			const verdictHoldRef = React.useRef(0);
			const dragRef = React.useRef(null);
			const quoteIdxRef = React.useRef(0);

			const showSpeech = React.useCallback((txt, ms = 5500) => {
				setSpeech(txt);
				if (speechTimerRef.current) clearTimeout(speechTimerRef.current);
				speechTimerRef.current = setTimeout(() => setSpeech(""), ms);
			}, []);

			// Auto-hide ONLY when fullscreen forensic lightbox is open (never hide behind transient popovers!)
			React.useEffect(() => {
				const check = () => {
					const lb = document.querySelector('.holmes-lightbox-backdrop');
					setHiddenByDialog(Boolean(lb));
				};
				check();
				const obs = new MutationObserver(check);
				obs.observe(document.body, { childList: true, subtree: true });
				return () => obs.disconnect();
			}, []);

			// Sync with DSH session running state
			React.useEffect(() => {
				if (safeRunning) {
					setDemoOverride(null);
					setLiveState((cur) => (cur === "tool_calling" ? cur : "thinking"));
					setStatusText((cur) => (cur.includes("正在执行") || cur.includes("YuNet") || cur.includes("JPEG") ? cur : "福尔摩斯正在推理中..."));
				} else if (Date.now() > verdictHoldRef.current) {
					setLiveState((cur) => (cur === "thinking" || cur === "tool_calling" ? "idle" : cur));
					setStatusText((cur) => (cur.includes("中") || cur.includes("...") ? "221B 待命中" : cur));
				}
			}, [safeRunning]);

			// Subscribe to custom Holmes forensic events from tool.call.toolview & Demo Gallery
			React.useEffect(() => {
				return bus.subscribe((ev) => {
					if (ev.type === "mascot:live" && ev.detail) {
						setDemoOverride(null);
						setLiveState(ev.detail.state || "tool_calling");
						if (ev.detail.statusText) setStatusText(ev.detail.statusText);
					} else if (ev.type === "mascot:verdict" && ev.detail) {
						setDemoOverride(null);
						verdictHoldRef.current = Date.now() + 25000;
						setLiveState(ev.detail.state || "idle");
						if (ev.detail.statusText) setStatusText(ev.detail.statusText);
						if (ev.detail.speech) showSpeech(ev.detail.speech, 8500);
					} else if (ev.type === "mascot:speak" && ev.detail) {
						if (ev.detail.state) setLiveState(ev.detail.state);
						if (ev.detail.text) showSpeech(ev.detail.text, 6000);
					}
				});
			}, [bus, showSpeech]);

			const toggleCollapsed = () => {
				setCollapsed((v) => {
					const next = !v;
					try { localStorage.setItem("holmes_mascot_collapsed", next ? "1" : "0"); } catch (_) {}
					return next;
				});
			};

			const onPointerDown = (e) => {
				if (e.button !== 0) return;
				dragRef.current = {
					startX: e.clientX,
					startY: e.clientY,
					origRight: pos.right,
					origBottom: pos.bottom,
					moved: false,
				};
				const onMove = (me) => {
					if (!dragRef.current) return;
					const dx = me.clientX - dragRef.current.startX;
					const dy = me.clientY - dragRef.current.startY;
					if (Math.abs(dx) > 4 || Math.abs(dy) > 4) dragRef.current.moved = true;
					const nextRight = Math.max(8, Math.min(window.innerWidth - 190, dragRef.current.origRight - dx));
					const nextBottom = Math.max(8, Math.min(window.innerHeight - 210, dragRef.current.origBottom - dy));
					setPos({ right: Math.round(nextRight), bottom: Math.round(nextBottom) });
				};
				const onUp = () => {
					window.removeEventListener("pointermove", onMove);
					window.removeEventListener("pointerup", onUp);
					const info = dragRef.current;
					dragRef.current = null;
					if (info && info.moved) {
						setPos((latest) => {
							try { localStorage.setItem("holmes_mascot_pos", JSON.stringify(latest)); } catch (_) {}
							return latest;
						});
					} else {
						const q = HOLMES_QUOTES[quoteIdxRef.current % HOLMES_QUOTES.length];
						quoteIdxRef.current += 1;
						showSpeech(q, 5500);
					}
				};
				window.addEventListener("pointermove", onMove);
				window.addEventListener("pointerup", onUp);
			};

			const effectiveState = demoOverride || liveState || "idle";
			const stateInfo = MASCOT_STATES.find((m) => m.key === effectiveState) || MASCOT_STATES[0];
			const effectiveStatus = demoOverride ? `${stateInfo.badge} (演示)` : statusText;

			return jsx.jsxs(React.Fragment, {
				children: [
					jsx.jsx(ForensicLightbox, {}),
					!hiddenByDialog &&
						jsx.jsx("div", {
							className: `holmes-mascot-root holmes-mascot-state-${effectiveState}`,
							style: { right: pos.right, bottom: pos.bottom },
							children: collapsed
								? jsx.jsx("button", {
										type: "button",
										className: "holmes-mascot-fab",
										title: "展开福尔摩斯 221B 助手",
										onClick: toggleCollapsed,
										children: jsx.jsx("img", {
											src: assetUrl("holmes-avatar.png"),
											alt: "Holmes",
											onError: (e) => handleMascotImgError(e, "holmes-avatar.png"),
										}),
									})
								: jsx.jsxs("div", {
										className: "holmes-mascot-stage",
										children: [
											speech &&
												jsx.jsx("div", {
													className: "holmes-mascot-bubble",
													onClick: () => setSpeech(""),
													children: speech,
												}),
											jsx.jsxs("div", {
												className: "holmes-mascot-canvas",
												onPointerDown,
												title: "拖动调整位置 · 点击聆听福尔摩斯语录",
												children: [
													jsx.jsx(MascotSvgFx, { state: effectiveState }),
													effectiveState === "tool_calling" && jsx.jsx("div", { className: "holmes-mascot-scanline" }),
													effectiveState === "verdict_fake" &&
														jsx.jsx("div", { className: "holmes-mascot-stamp fake", children: "真凶现形 · FAKE" }),
													effectiveState === "verdict_real" &&
														jsx.jsx("div", { className: "holmes-mascot-stamp real", children: "真迹无误 · REAL" }),
													effectiveState === "verdict_uncertain" &&
														jsx.jsx("div", { className: "holmes-mascot-stamp uncertain", children: "证据受限 · ?" }),
													jsx.jsx("img", {
														className: "holmes-mascot-sprite",
														src: assetUrl(stateInfo.sprite),
														alt: `Holmes ${effectiveState}`,
														draggable: false,
														onError: (e) => handleMascotImgError(e, stateInfo.sprite),
													}),
												],
											}),
											jsx.jsxs("div", {
												className: "holmes-mascot-dock",
												children: [
													jsx.jsxs("div", {
														className: "holmes-mascot-status-row",
														children: [
															jsx.jsx("span", { className: "holmes-mascot-status-text", title: effectiveStatus, children: effectiveStatus }),
															jsx.jsxs("div", {
																style: { display: "flex", alignItems: "center", gap: 4 },
																children: [
																	jsx.jsx("button", {
																		type: "button",
																		className: "holmes-mascot-mini-btn",
																		"data-holmes-theme-toggle": "true",
																		title: isDarkTheme ? "切换羊皮纸浅色主题" : "切换贝克街暗黑主题",
																		onClick: toggleThemeMode,
																		children: isDarkTheme ? "☀" : "☾",
																	}),
																	jsx.jsx("button", {
																		type: "button",
																		className: "holmes-mascot-mini-btn",
																		title: "收起为悬浮图标",
																		onClick: toggleCollapsed,
																		children: "−",
																	}),
																],
															}),
														],
													}),
													jsx.jsxs("div", {
														className: "holmes-mood-dots",
														title: "评委演示开关：点击实时预览 6 种侦探神态",
														children: [
															MASCOT_STATES.map((m) =>
																jsx.jsx(
																	"button",
																	{
																		type: "button",
																		className: `holmes-mood-dot${effectiveState === m.key ? " active" : ""}`,
																		style: { backgroundColor: m.dot, color: m.dot },
																		title: `预览：${m.label}`,
																		onClick: () => {
																			if (demoOverride === m.key) {
																				setDemoOverride(null);
																			} else {
																				setDemoOverride(m.key);
																				showSpeech(`切换演示神态：${m.badge}`, 2800);
																			}
																		},
																	},
																	m.key
																)
															),
														],
													}),
												],
											}),
										],
									}),
						}),
				],
			});
		}

		// ── Right-Sidebar "案件卷宗 / Caseboard" Tab (`sidebar.right.pane.tab`) ─────
		function CaseboardPane() {
			const store = useHolmesStore();
			const [selectedBoxIdx, setSelectedBoxIdx] = React.useState(0);
			const [exporting, setExporting] = React.useState(false);

			React.useEffect(() => {
				store.hydrateFromServer();
			}, [store]);

			const st = store.getState();
			const reports = st.order.map((id) => st.reportsByRunId[id]).filter(Boolean);
			const active = (st.activeRunId && st.reportsByRunId[st.activeRunId]) || reports[0] || null;

			if (!active) {
				return jsx.jsxs("div", {
					className: "holmes-caseboard",
					children: [
						jsx.jsx("div", {
							style: { fontSize: 15, fontWeight: 750, color: "var(--holmes-brass)" },
							children: "🗂️ 福尔摩斯案件卷宗 (Caseboard)",
						}),
						jsx.jsx("p", {
							style: { margin: 0, fontSize: 12.5, color: "var(--holmes-ink-muted)", lineHeight: 1.6 },
							children: "上传一张图片并让福尔摩斯取证后，这里会自动展示交互式检测标框、隐式溯源/压缩档案与全部 1:1 高清证物切片。",
						}),
					],
				});
			}

			const vm = verdictVisualMeta(active.verdict, active.fake_prob);
			const tm = tierMeta(active.evidence_tier);
			const regions = Array.isArray(active.regions) ? active.regions : [];
			const artifacts = Array.isArray(active.artifacts) ? active.artifacts : [];
			const meta = active.prefill?.metadata || {};
			const cp = meta.compression_profile || {};
			const wm = active.prefill?.watermark || {};

			return jsx.jsxs("div", {
				className: "holmes-caseboard",
				children: [
					// Case selector strip
					reports.length > 1 &&
						jsx.jsx("div", {
							style: { display: "flex", gap: 6, overflowX: "auto", paddingBottom: 2 },
							children: reports.slice(0, 8).map((r) => {
								const isCur = r.run_id === active.run_id;
								return jsx.jsx(
									"button",
									{
										type: "button",
										className: "holmes-btn",
										style: isCur ? { background: "rgba(229,169,60,0.28)", borderColor: "var(--holmes-brass)" } : { opacity: 0.72 },
										onClick: () => {
											store.setActiveRunId(r.run_id);
											setSelectedBoxIdx(0);
										},
										children: `${r.fake_prob ?? "?"}% · ${(r.image_name || r.run_id).slice(0, 12)}`,
									},
									r.run_id
								);
							}),
						}),

					// Verdict Banner
					jsx.jsxs("div", {
						style: { display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8, flexWrap: "wrap" },
						children: [
							jsx.jsx("span", {
								className: "holmes-verdict-pill",
								style: { color: vm.color, background: vm.bg, border: `1px solid ${vm.border}` },
								children: `${vm.label} · ${active.fake_prob}%`,
							}),
							jsx.jsx("span", {
								className: "holmes-meta-pill",
								style: { color: tm.color, background: tm.bg, borderColor: tm.border },
								children: tm.label,
							}),
						],
					}),

					// Interactive Bounding-Box Overlay Canvas
					active.image_url &&
						jsx.jsxs("div", {
							className: "holmes-cb-canvas-wrap",
							children: [
								jsx.jsx("img", { src: active.image_url, alt: active.image_name || "evidence" }),
								regions.length > 0 &&
									jsx.jsx("svg", {
										className: "holmes-cb-svg",
										viewBox: "0 0 1000 1000",
										preserveAspectRatio: "none",
										children: regions.map((reg, idx) => {
											const [x1, y1, x2, y2] = reg.box;
											const sel = idx === selectedBoxIdx;
											const stroke = sel ? "#38bdf8" : "#e5a93c";
											return jsx.jsxs(
												"g",
												{
													style: { cursor: "pointer" },
													onClick: () => {
														setSelectedBoxIdx(idx);
														if (reg.artifactFile) {
															const ai = artifacts.findIndex((a) => a.file === reg.artifactFile);
															if (ai >= 0) store.openLightbox(active, ai);
														}
													},
													children: [
														jsx.jsx("rect", {
															x: x1,
															y: y1,
															width: Math.max(8, x2 - x1),
															height: Math.max(8, y2 - y1),
															fill: sel ? "rgba(56, 189, 248, 0.16)" : "rgba(229, 169, 60, 0.08)",
															stroke,
															strokeWidth: sel ? 7 : 4,
															rx: 8,
														}),
													],
												},
												idx
											);
										}),
									}),
							],
						}),

					// Clickable ROI Region Pills
					regions.length > 0 &&
						jsx.jsxs("div", {
							className: "holmes-cb-box-list",
							children: [
								jsx.jsx("div", {
									style: { fontSize: 11.5, fontWeight: 700, color: "var(--holmes-brass)" },
									children: `🎯 交互式取证区域标框 (${regions.length})`,
								}),
								regions.map((reg, idx) =>
									jsx.jsxs(
										"button",
										{
											type: "button",
											className: `holmes-cb-box-item${idx === selectedBoxIdx ? " active" : ""}`,
											onClick: () => setSelectedBoxIdx(idx),
											children: [
												jsx.jsx("span", { children: reg.label || TOOL_SHORT_NAMES[reg.tool] || reg.tool }),
												jsx.jsx("span", {
													style: { fontSize: 10.5, color: "var(--holmes-ink-muted)", fontFamily: "monospace" },
													children: `[${reg.box.join(",")}]`,
												}),
											],
										},
										idx
									)
								),
							],
						}),

					// Compression & Provenance Dossier
					jsx.jsxs("div", {
						className: "holmes-cb-meta-grid",
						children: [
							jsx.jsxs("div", {
								className: "holmes-cb-meta-card",
								children: [
									jsx.jsx("div", { className: "holmes-cb-meta-k", children: "隐式溯源状态" }),
									jsx.jsx("div", { className: "holmes-cb-meta-v", children: meta.provenance_status || "STRIPPED_NEUTRAL" }),
								],
							}),
							jsx.jsxs("div", {
								className: "holmes-cb-meta-card",
								children: [
									jsx.jsx("div", { className: "holmes-cb-meta-k", children: "盲估 JPEG 质量" }),
									jsx.jsx("div", { className: "holmes-cb-meta-v", children: `Q${cp.q_est ?? "unknown"}` }),
								],
							}),
							jsx.jsxs("div", {
								className: "holmes-cb-meta-card",
								children: [
									jsx.jsx("div", { className: "holmes-cb-meta-k", children: "原始分辨率" }),
									jsx.jsx("div", {
										className: "holmes-cb-meta-v",
										children: Array.isArray(active.image_size) ? `${active.image_size[0]} × ${active.image_size[1]}` : "-",
									}),
								],
							}),
							jsx.jsxs("div", {
								className: "holmes-cb-meta-card",
								children: [
									jsx.jsx("div", { className: "holmes-cb-meta-k", children: "显式水印命中" }),
									jsx.jsx("div", {
										className: "holmes-cb-meta-v",
										children:
											Array.isArray(wm.explicit_ai_watermark_hits) && wm.explicit_ai_watermark_hits.length
												? wm.explicit_ai_watermark_hits.join(", ")
												: "无命中",
									}),
								],
							}),
						],
					}),

					// Evidence Crop Gallery
					artifacts.length > 0 &&
						jsx.jsxs("div", {
							style: { display: "flex", flexDirection: "column", gap: 8 },
							children: [
								jsx.jsx("div", {
									style: { fontSize: 11.5, fontWeight: 700, color: "var(--holmes-brass)" },
									children: `🔬 1:1 证物拼板图集 (${artifacts.length})`,
								}),
								jsx.jsx("div", {
									style: { display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 },
									children: artifacts.map((art, idx) =>
										jsx.jsxs(
											"button",
											{
												type: "button",
												className: "holmes-thumb-btn",
												style: { flex: "unset", width: "100%" },
												onClick: () => store.openLightbox(active, idx),
												children: [
													jsx.jsx("img", { src: art.url, alt: art.file, loading: "lazy" }),
													jsx.jsx("div", {
														className: "holmes-thumb-cap",
														children: TOOL_SHORT_NAMES[art.tool] || art.tool || art.file,
													}),
												],
											},
											art.file || idx
										)
									),
								}),
							],
						}),

					// Export button inside Caseboard
					jsx.jsx("button", {
						type: "button",
						className: "holmes-btn",
						style: { justifyContent: "center" },
						disabled: exporting,
						onClick: async () => {
							setExporting(true);
							try {
								await exportForensicDossierHtml(active);
							} finally {
								setExporting(false);
							}
						},
						children: exporting ? "⏳ 正在打包独立 HTML 鉴定书..." : "📄 导出《福尔摩斯鉴真鉴定书》",
					}),
				],
			});
		}

		function CaseboardTitle() {
			return jsx.jsx("span", { children: "案件卷宗" });
		}

		let dshThemeService = null;

		function applyHolmesThemeMode(mode) {
			if (typeof document === "undefined") return;
			const isDark = mode !== "light";
			const root = document.documentElement;
			const body = document.body;
			if (isDark) {
				root.classList.add("dark");
				root.classList.remove("light");
				root.setAttribute("data-theme", "dark");
				root.setAttribute("data-color-scheme", "dark");
				if (body) {
					body.classList.add("dark");
					body.setAttribute("data-theme", "dark");
					body.setAttribute("data-color-scheme", "dark");
				}
			} else {
				root.classList.remove("dark");
				root.classList.add("light");
				root.setAttribute("data-theme", "light");
				root.setAttribute("data-color-scheme", "light");
				if (body) {
					body.classList.remove("dark");
					body.setAttribute("data-theme", "light");
					body.setAttribute("data-color-scheme", "light");
				}
			}
			try {
				if (dshThemeService && typeof dshThemeService.setMode === "function") {
					dshThemeService.setMode(mode);
				} else if (dshThemeService && typeof dshThemeService.setTheme === "function") {
					dshThemeService.setTheme(mode);
				}
			} catch (_) {}
		}

		// ── Locale & Global Chrome Injection ─────────────────────────────────────────
		function patchLocaleService(locale) {
			if (!locale || typeof locale.translate !== "function" || locale.__holmesPatched) return;
			const origTranslate = locale.translate.bind(locale);
			locale.translate = function (ns, key, params) {
				const nsMap = LOCALE_OVERRIDES[ns];
				if (nsMap) {
					const active = String(locale.getSnapshot?.()?.active || "zh").toLowerCase();
					const lang = active.startsWith("zh") ? "zh" : "en";
					const hit = nsMap[lang]?.[key] ?? nsMap.en?.[key];
					if (hit !== undefined) return hit;
				}
				return origTranslate(ns, key, params);
			};
			locale.__holmesPatched = true;
			// Prefer Chinese workstation locale on fresh browser sessions
			try {
				const cur = String(locale.getSnapshot?.()?.active || "").toLowerCase();
				if (!cur.startsWith("zh")) {
					if (typeof locale.setLocale === "function") locale.setLocale("zh-CN");
					else if (typeof locale.setActive === "function") locale.setActive("zh-CN");
					else if (typeof locale.publish === "function") locale.publish("zh-CN", false);
				} else if (typeof locale.publish === "function" && locale.snapshot?.active) {
					locale.publish(locale.snapshot.active, false);
				}
			} catch (_) {}
		}

		function injectHolmesChrome() {
			if (typeof document === "undefined") return;
			// Apply default Baker Street Dark theme (respecting user's saved preference)
			let initTheme = "dark";
			try {
				const saved = localStorage.getItem("holmes_theme_pref");
				if (saved === "light" || saved === "dark") initTheme = saved;
			} catch (_) {}
			applyHolmesThemeMode(initTheme);
			// Auto-dismiss first-run welcome modal so judges enter 221B Lab immediately!
			if (!window.__holmesAutoDismissAttached) {
				window.__holmesAutoDismissAttached = true;
				const tryDismissWelcome = () => {
					const dialogs = document.querySelectorAll('[role="dialog"]');
					for (const dlg of dialogs) {
						const txt = dlg.innerText || "";
						if (txt.includes("Holmes 221B") || txt.includes("福尔摩斯 AI 鉴真实验室")) {
							const btns = Array.from(dlg.querySelectorAll("button"));
							const enterBtn = btns.find((b) => /Enter 221B Lab|进入 221B 实验室/i.test(b.innerText || ""));
							if (enterBtn) {
								enterBtn.click();
								return true;
							}
						}
					}
					return false;
				};
				if (!tryDismissWelcome()) {
					const obs = new MutationObserver(() => {
						if (tryDismissWelcome()) obs.disconnect();
					});
					obs.observe(document.documentElement, { childList: true, subtree: true });
					setTimeout(() => obs.disconnect(), 12000);
				}
			}
			const applyTitle = () => {
				if (
					document.title !== APP_TITLE &&
					(!document.title || document.title.includes("DeepSeek") || document.title === "DSH")
				) {
					document.title = APP_TITLE;
				}
			};
			applyTitle();
			const titleEl = document.querySelector("title");
			if (titleEl && typeof MutationObserver !== "undefined" && !window.__holmesTitleObserver) {
				window.__holmesTitleObserver = new MutationObserver(applyTitle);
				window.__holmesTitleObserver.observe(titleEl, { childList: true, characterData: true, subtree: true });
			}
			const styleId = "holmes-baker-street-theme";
			let style = document.getElementById(styleId);
			if (!style) {
				style = document.createElement("style");
				style.id = styleId;
				document.head.appendChild(style);
			}
			style.textContent = HOLMES_CSS;

			const dataUrl = "data:image/svg+xml," + encodeURIComponent(HOLMES_FAVICON_SVG);
			const icons = document.querySelectorAll('link[rel="icon"]');
			if (icons.length > 0) {
				icons.forEach((el) => { el.href = dataUrl; });
			} else {
				const link = document.createElement("link");
				link.rel = "icon";
				link.type = "image/svg+xml";
				link.href = dataUrl;
				document.head.appendChild(link);
			}
		}

		// ── Plugin Entrypoint ────────────────────────────────────────────────────────
		const inject = ["slots", "locale"];
		function apply(ctx) {
			ensureHolmesRuntime();
			injectHolmesChrome();
			patchLocaleService(ctx.locale);
			try {
				ctx.inject(["theme"], (c) => {
					dshThemeService = c.theme;
					let pref = "dark";
					try {
						const saved = localStorage.getItem("holmes_theme_pref");
						if (saved === "light" || saved === "dark") pref = saved;
					} catch (_) {}
					applyHolmesThemeMode(pref);
				});
			} catch (_) {}

			// 1. Sidebar brand mark & lockup
			ctx.slots.inject("sidebar.brand.mark", () =>
				ctx.slots.inject("sidebar.brand.name", function* () {
					yield ctx.slots.register({ name: "sidebar.brand.mark" }, SidebarBrandMark);
					yield ctx.slots.register({ name: "sidebar.brand.name" }, SidebarBrandName);
				})
			);

			// 2. Hero emblem + subtitle + One-Click Demo Case Gallery
			ctx.slots.inject("conversation.hero.brand.mark", function* () {
				yield ctx.slots.register({ name: "conversation.hero.brand.mark" }, HeroBrandMark);
			});

			// 3. Animated Anime Detective Holmes Mascot + Fullscreen Lightbox in shell.overlay
			ctx.slots.inject("shell.overlay", () =>
				ctx.slots.register({ name: "shell.overlay", id: "holmes.mascot-overlay" }, HolmesMascotOverlay)
			);

			// 4. Custom Forensic Verdict Card for native `holmes_investigate` tool
			ctx.slots.inject("tool.call.toolview", () =>
				ctx.slots.register({ name: "tool.call.toolview", key: "holmes_investigate" }, ForensicVerdictCard)
			);

			// 5. Post-Verdict Action Strip in conversation.chat.turnTail
			ctx.slots.inject("conversation.chat.turnTail", () =>
				ctx.slots.register({ name: "conversation.chat.turnTail", id: "holmes.post-verdict-actions" }, HolmesTurnTail)
			);

			// 6. Right-Sidebar "案件卷宗 / Caseboard" tab (mounted when sidebarRight is active)
			ctx.inject(["sidebarRight", "sidebarRightTabs"], (c) => {
				sidebarRightService = c.sidebarRight;
				c.effect(
					() =>
						c.sidebarRightTabs.register({
							id: CASEBOARD_ID,
							kind: CASEBOARD_KIND,
							priority: "extension",
							title: () => "案件卷宗",
							guide: [
								{
									id: "caseboard",
									order: 5,
									title: () => "福尔摩斯案件卷宗",
									description: () => "交互式检测标框、隐式溯源画像与 1:1 高清证物图集",
								},
							],
						}),
					"holmes: caseboard tab type"
				);
				c.effect(
					() =>
						c.slots.inject("sidebar.right.pane.tab", () =>
							c.slots.register({ name: "sidebar.right.pane.tab", key: CASEBOARD_ID }, CaseboardPane)
						),
					"holmes: caseboard body"
				);
				c.effect(
					() =>
						c.slots.inject("sidebar.right.pane.tab.title", () =>
							c.slots.register({ name: "sidebar.right.pane.tab.title", key: CASEBOARD_ID }, CaseboardTitle)
						),
					"holmes: caseboard title"
				);
			});
		}

		exports.apply = apply;
		exports.inject = inject;
		return module.exports;
	},
});
