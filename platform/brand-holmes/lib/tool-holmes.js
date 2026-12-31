/**
 * Native Holmes DSH Tool (`holmes_investigate`) with real-time forensic trajectory
 * streaming, automatic uploaded-image resolution, visual artifact archiving, and
 * structured dossier emission for `ForensicVerdictCard` & right-sidebar Caseboard.
 */
import { spawn } from 'node:child_process';
import { randomBytes } from 'node:crypto';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { createInterface } from 'node:readline';
import { fileURLToPath, pathToFileURL } from 'node:url';

let defineTool;
try {
  ({ defineTool } = await import('@deepseek-ai/dsh-tools'));
} catch {
  const rt = process.env.REVIEW_DSH_RT || '/root/.cache/review-dsh-runtime';
  ({ defineTool } = await import(pathToFileURL(`${rt}/node_modules/@deepseek-ai/dsh-tools/lib/index.js`).href));
}

export const name = 'tool-holmes-investigate';
export const inject = ['tools', 'attachments'];

const TOOL_LABELS = {
  inspect_metadata_and_compression: 'Turn-0 隐式溯源、压缩画像与纯 CPU 光学/VAE 物理分析',
  visual_probe: 'Track-3 双编码器 Effort 视觉探针 (CLIP-L/336 + DINOv2-L/392) 与神经异常热力图',
  scan_watermarks_and_ocr: '四角显式 AI 水印 OCR',
  detail_focus: '1:1 自然色人脸/SRM 局部细节自动聚焦切片',
  inspect_text_anomalies: 'TextPecker 文字笔画畸变取证',
  inspect_face_and_boundary: 'ForensicZoom 双瞳高光与换脸接缝核验',
  inspect_region: '1:1 无损局部高清放大',
  analyze_local_tamper_signals: 'JPEG Ghost / BAG / NLF 局部篡改探测',
  read_panels: '多格拼图 / 长图高清分片精读',
};

const REGIME_CN = {
  low_res_video_or_crop: '低清视频/人脸裁剪 (≤280px)',
  mid_res_portrait: '中清人像/说话头 (≤550px)',
  high_res_photo: '高清全图/局部编辑 (>550px)',
};

const HYPOTHESIS_CN = {
  H1_FULL_AIGC: 'MAP 优胜假设: H1 全图 AIGC',
  H2_LOCAL_VAE: 'MAP 优胜假设: H2 局部 2×2/4×4 VAE 空间相位',
  H3_DIT16_PLV: 'MAP 优胜假设: H3 16×16 DiT 奇数谐波复相位锁定',
  H4_RESIZED_ODD16_COMB: 'MAP 优胜假设: H4 跨尺度奇次子谐波梳状峰',
  MID_PORTRAIT_HEAVY_JPEG_SHIELD: '抗重压门控保护模式 (Q≤64)',
  MID_PORTRAIT_BLUR_SHIELD: '抗高斯模糊自适应护栏 (es_d21)',
  MID_PORTRAIT_DUAL: '512px 人像双视角+物理双轨',
  LOW_RES_GAN_DIFF: '低清纯 GAN 物理 + 2× Lanczos 说话头双视角',
  LOW_RES_NEURAL_AVATAR: '低清神经说话头 / 数字人双假设 MAP',
  PROVENANCE_HARD_PROOF: '隐式元数据硬溯源',
  STANDARD_REGIME: '标准正交融合',
};

const VERDICT_CN = {
  FULL_AI_GENERATED: '全图 AI 生成',
  REAL_WITH_LOCAL_AI_EDIT: '局部 AI 伪造 / 编辑',
  LIKELY_REAL: '大概率真实拍摄',
  UNCERTAIN_HEAVILY_DEGRADED: '重度退化难以定案',
};

const TIER_CN = {
  A_HARD_PROOF: 'Tier-A 硬证据',
  B_CORROBORATED_SIGNALS: 'Tier-B 多维佐证',
  C_SOFT_STYLE_ONLY: 'Tier-C 软风格线索',
  NONE: '无异常证据',
};

function sanitizeJson(value) {
  if (value === undefined) return null;
  try {
    return JSON.parse(
      JSON.stringify(value, (_k, v) => {
        if (typeof v === 'bigint') return Number(v);
        if (typeof v === 'number') {
          if (!Number.isFinite(v)) return null;
          if (Object.is(v, -0)) return 0;
        }
        return v;
      })
    );
  } catch {
    return String(value);
  }
}

/**
 * Tracks DSH `tool/ptc-dispatch-start` / `tool/ptc-dispatch` subcalls and enforces
 * session-format invariants (unique subCallId, strict-equal start/finish payloads,
 * reverse-order settlement before parent returns).
 */
export function createDispatchTracker(session, rootCallId, parentCallId) {
  let seq = 0;
  const open = new Map();
  const order = [];

  function canEmit() {
    return Boolean(session && typeof session.append === 'function' && rootCallId && parentCallId);
  }

  function start(toolName, argsObj, overrideParentId) {
    if (!canEmit()) return null;
    const effParent =
      overrideParentId && (overrideParentId === rootCallId || open.has(overrideParentId))
        ? overrideParentId
        : parentCallId;
    const subCallId = `${parentCallId}:hm:${++seq}`;
    const payload = {
      rootCallId,
      parentCallId: effParent,
      subCallId,
      name: String(toolName || 'step'),
      arguments: sanitizeJson(argsObj ?? {}),
    };
    try {
      session.append('tool/ptc-dispatch-start', payload);
      open.set(subCallId, payload);
      order.push(subCallId);
      return subCallId;
    } catch {
      return null;
    }
  }

  function finish(subCallId, text, isError = false) {
    if (!canEmit() || !subCallId) return false;
    const started = open.get(subCallId);
    if (!started) return false;
    open.delete(subCallId);
    const bodyText = typeof text === 'string' && text.length > 0 ? text : (isError ? '执行异常' : '已完成');
    try {
      session.append('tool/ptc-dispatch', {
        ...started,
        isError: Boolean(isError),
        content: [{ type: 'text', text: bodyText }],
      });
      return true;
    } catch {
      return false;
    }
  }

  function emitInstant(toolName, argsObj, text, overrideParentId, isError = false) {
    const id = start(toolName, argsObj, overrideParentId);
    if (id) finish(id, text, isError);
    return id;
  }

  function settleAll(fallbackText = '已结束', isError = false) {
    for (let i = order.length - 1; i >= 0; i--) {
      const id = order[i];
      if (open.has(id)) finish(id, fallbackText, isError);
    }
  }

  return { start, finish, emitInstant, settleAll };
}

function createHolmesProjector(tracker) {
  let activeStageSubId = null;
  let activeStageKey = null;
  const activeTools = new Map();

  function settleActiveTools(msg, isErr) {
    for (const [, subId] of activeTools) {
      tracker.finish(subId, msg, isErr);
    }
    activeTools.clear();
  }

  function handle(ev) {
    if (!ev || typeof ev !== 'object') return;
    const kind = String(ev.event || '');

    if (kind === 'stage') {
      const st = String(ev.stage || 'stage');
      settleActiveTools('切换阶段', false);
      if (activeStageSubId) {
        tracker.finish(activeStageSubId, '阶段完成', false);
        activeStageSubId = null;
      }
      activeStageKey = st;
      activeStageSubId = tracker.start(`stage_${st}`, {
        stage: st,
        label: ev.label || st,
      });
      return;
    }

    if (kind === 'prefill') {
      const meta = ev.metadata || {};
      const wm = ev.watermark || {};
      const cp = meta.compression_profile || {};
      const summaryLines = [
        `隐式溯源状态: ${meta.provenance_status || 'STRIPPED_NEUTRAL'}`,
        `估算 JPEG 质量: Q${cp.q_est ?? 'unknown'} | 截图/图文: ${Boolean(cp.is_digital_graphic_or_screenshot)}`,
        `显式 AI 水印命中: ${Array.isArray(wm.explicit_ai_watermark_hits) && wm.explicit_ai_watermark_hits.length ? wm.explicit_ai_watermark_hits.join(', ') : '未检出'}`,
      ];
      tracker.emitInstant(
        'turn0_prefill',
        {
          _label: 'Turn-0 隐式溯源与显式水印初检',
          provenance_status: meta.provenance_status || 'STRIPPED_NEUTRAL',
          q_est: cp.q_est ?? null,
        },
        summaryLines.join('\n'),
        activeStageSubId || undefined,
        false
      );
      return;
    }

    if (kind === 'visual_probe') {
      const vp = ev.visual_probe || {};
      const perModel = vp.per_model_prob && typeof vp.per_model_prob === 'object'
        ? Object.entries(vp.per_model_prob).map(([k, v]) => `${k}=${v}%`).join(' | ')
        : '';
      const summaryLines = [
        `开源双编码器 Effort 探针综合伪造概率: ${vp.probe_prob ?? '-'}% (${vp.predicted_subtype_cn || vp.predicted_subtype || '-'})`,
        perModel ? `编码器明细: ${perModel}` : '',
        `空间热力峰值: ${vp.patch_peak_prob != null ? `${Math.round(Number(vp.patch_peak_prob) * 100)}%` : '-'}`,
      ].filter(Boolean);
      tracker.emitInstant(
        'visual_probe',
        {
          _label: 'Track-3 开源双编码器 Effort 纯 CPU 视觉探针',
          probe_prob: vp.probe_prob ?? null,
          subtype: vp.predicted_subtype ?? null,
        },
        summaryLines.join('\n'),
        activeStageSubId || undefined,
        false
      );
      return;
    }

    if (kind === 'action') {
      const cid = String(ev.call_id || `t_${Date.now()}_${Math.random()}`);
      const toolName = String(ev.tool || 'forensic_tool');
      const subId = tracker.start(
        toolName,
        {
          ...(ev.args && typeof ev.args === 'object' ? ev.args : {}),
          _label: TOOL_LABELS[toolName] || toolName,
        },
        activeStageSubId || undefined
      );
      if (subId) activeTools.set(cid, subId);
      return;
    }

    if (kind === 'tool_result' || kind === 'tool_error') {
      const cid = String(ev.call_id || '');
      const subId = activeTools.get(cid);
      const isErr = kind === 'tool_error';
      const parts = [];
      if (ev.preview) parts.push(String(ev.preview).slice(0, 900));
      if (ev.frames > 0) parts.push(`回传 1:1 取证高清视图 ${ev.frames} 张`);
      const outText = parts.join('\n') || (isErr ? '取证工具调用异常' : '取证结果已回填');
      if (subId) {
        activeTools.delete(cid);
        tracker.finish(subId, outText, isErr);
      } else {
        tracker.emitInstant(String(ev.tool || 'forensic_tool'), {}, outText, activeStageSubId || undefined, isErr);
      }
      return;
    }

    if (kind === 'thought') {
      const txt = String(ev.text || '').trim();
      if (!txt) return;
      tracker.emitInstant(
        'holmes_reasoning',
        {
          _label: '福尔摩斯视觉推理思考链',
          stage: activeStageKey || 'visual_forensics_loop',
          step: ev.thought_step ?? 0,
        },
        txt.slice(0, 4000),
        activeStageSubId || undefined,
        false
      );
    }
  }

  function finishAll(msg, isErr) {
    settleActiveTools(msg, isErr);
    if (activeStageSubId) {
      tracker.finish(activeStageSubId, msg, isErr);
      activeStageSubId = null;
    }
    tracker.settleAll(msg, isErr);
  }

  return { handle, finishAll };
}

function resolveMaybeRelative(p, baseDir) {
  if (!p || typeof p !== 'string') return '';
  const trimmed = p.trim();
  if (!trimmed) return '';
  if (path.isAbsolute(trimmed)) return trimmed;
  return baseDir ? path.resolve(baseDir, trimmed) : path.resolve(trimmed);
}

/**
 * Resolves the target image path from either explicit `args.image_path`, curated demos,
 * or the user's most recently uploaded image attachment in the active DSH session!
 */
async function resolveInputImage(args, exec, attachments, runDir, cwd) {
  const hint = typeof args?.image_path === 'string' ? args.image_path.trim() : '';

  // 1. Direct filesystem path (absolute or relative to workspace cwd)
  if (hint && !['latest', 'uploaded', 'current', 'auto'].includes(hint.toLowerCase())) {
    const direct = resolveMaybeRelative(hint, cwd);
    if (direct && fs.existsSync(direct) && fs.statSync(direct).isFile()) {
      return { filePath: direct, displayName: path.basename(direct), source: 'filesystem' };
    }
    // Check curated demos dir by filename
    const demosDir = process.env.HOLMES_DEMOS_DIR || path.resolve(fileURLToPath(new URL('../..', import.meta.url)), 'demos');
    const demoCandidate = path.join(demosDir, path.basename(hint));
    if (fs.existsSync(demoCandidate) && fs.statSync(demoCandidate).isFile()) {
      return { filePath: demoCandidate, displayName: path.basename(demoCandidate), source: 'demo' };
    }
  }

  // 2. Auto-discover from active DSH session's uploaded image/file attachments!
  const session = exec?.agent?.session;
  const events = typeof session?.snapshotEvents === 'function' ? session.snapshotEvents() : [];
  const imageRefs = [];
  for (let i = events.length - 1; i >= 0; i--) {
    const ev = events[i];
    if (!ev || ev.type !== 'user/message') continue;
    const content = Array.isArray(ev.data?.content)
      ? ev.data.content
      : (Array.isArray(ev.data?.message?.content) ? ev.data.message.content : []);
    for (let j = content.length - 1; j >= 0; j--) {
      const part = content[j];
      if (!part || typeof part !== 'object') continue;
      if (part.type === 'image' && part.attachment) {
        imageRefs.push({ kind: 'image', ref: part.attachment });
      } else if (part.type === 'file' && part.attachment) {
        const fn = String(part.attachment.name || '').toLowerCase();
        if (/\.(jpe?g|png|webp|heic|heif|bmp|gif|tiff?)$/.test(fn)) {
          imageRefs.push({ kind: 'file', ref: part.attachment });
        }
      }
    }
  }

  let chosen = null;
  if (imageRefs.length > 0) {
    if (hint && !['latest', 'uploaded', 'current', 'auto'].includes(hint.toLowerCase())) {
      const baseHint = path.basename(hint).toLowerCase();
      chosen =
        imageRefs.find(({ ref }) => {
          const rName = String(ref.name || '').toLowerCase();
          const rId = String(ref.attachmentId || '').toLowerCase();
          return rName === baseHint || rId === baseHint || rName.includes(baseHint);
        }) || imageRefs[0];
    } else {
      chosen = imageRefs[0];
    }
  }

  if (chosen && attachments) {
    try {
      const hostPath =
        chosen.kind === 'image'
          ? attachments.imageHostPath?.(chosen.ref)
          : attachments.fileHostPath?.(chosen.ref);
      if (hostPath && fs.existsSync(hostPath)) {
        return {
          filePath: hostPath,
          displayName: chosen.ref.name || path.basename(hostPath),
          source: 'session_attachment_host',
        };
      }
    } catch {
      // fall through to readImage
    }
    if (chosen.kind === 'image' && typeof attachments.readImage === 'function') {
      const stored = await attachments.readImage(chosen.ref);
      const ext = stored.attachment?.mediaType === 'image/png'
        ? '.png'
        : (stored.attachment?.mediaType === 'image/webp' ? '.webp' : '.jpg');
      const outPath = path.join(runDir, `input_upload${ext}`);
      fs.writeFileSync(outPath, Buffer.from(stored.data));
      return {
        filePath: outPath,
        displayName: chosen.ref.name || `input_upload${ext}`,
        source: 'session_attachment_bytes',
      };
    }
  }

  throw new Error(
    '未找到待鉴伪的图片：请先拖拽或上传一张图片到对话中，或在参数中提供有效的本地图片路径 `image_path`。'
  );
}

function buildHumanSummary(report) {
  const verdictCn = VERDICT_CN[report.verdict] || report.verdict || '异常';
  const regimeCn = REGIME_CN[report.regime] || report.regime || '标准图像';
  const hypCn = HYPOTHESIS_CN[report.winning_hypothesis] || '';
  const lines = [
    `=== Holmes（福尔摩斯 221B）AI 图像与 Deepfake 鉴真结论 ===`,
    `最终判定: ${verdictCn} (${report.verdict}) | 贝叶斯 MAP 融合伪造概率: ${report.fake_prob ?? '-'}% | 分辨率模式: ${regimeCn}${hypCn ? ` | ${hypCn}` : ''}`,
    `伪造类型: ${report.forgery_type || 'none'} | 耗时: ${report.elapsed_sec ?? '-'}s${report.heavy_jpeg_gated ? ' | 🛡️ 已触发 Q≤64 抗重压护栏' : ''}${report.webp_deblock_compensated ? ' | 🛡️ 已启用 WebP VP8 去块补偿' : ''}`,
  ];
  // 3-Track Forensic Telemetry summary
  const tParts = [];
  if (report.vlm_fake_prob != null) {
    let vStr = `MLLM视觉=${report.vlm_fake_prob}%`;
    if (report.p1a_holistic_prob != null && report.p1b_detail_prob != null) {
      vStr += ` (全局${report.p1a_holistic_prob}% ∥ 1:1细节${report.p1b_detail_prob}%)`;
    }
    tParts.push(vStr);
  }
  if (report.physics_fake_prob != null) {
    let pStr = `纯CPU光学/VAE/PLV物理=${report.physics_fake_prob}%`;
    if (report.optical_coupling_prob != null && report.vae_rolloff_prob != null && report.regime === 'high_res_photo') {
      const plvPart = report.plv16_prob != null ? ` / DiT16-PLV ${report.plv16_prob}%` : '';
      pStr += ` (Bayer光学${report.optical_coupling_prob}% / 焦内VAE${report.vae_rolloff_prob}%${plvPart})`;
    }
    tParts.push(pStr);
  }
  if (report.visual_probe_prob != null) {
    const pm = report.visual_probe_per_model && typeof report.visual_probe_per_model === 'object'
      ? Object.entries(report.visual_probe_per_model).map(([k, v]) => `${k} ${v}%`).join(' / ')
      : '';
    tParts.push(`开源视觉探针=${report.visual_probe_prob}%${pm ? ` (${pm})` : ''}${report.visual_probe_subtype_cn ? ` [${report.visual_probe_subtype_cn}]` : ''}`);
  }
  if (tParts.length > 0) lines.push(`四轨正交取证遥测: ${tParts.join(' | ')}`);
  if (Array.isArray(report.physics_flags) && report.physics_flags.length > 0) {
    lines.push(`纯CPU物理异常信号: ${report.physics_flags.join('；')}`);
  }
  if (report.summary) lines.push(`核心结论: ${report.summary}`);
  if (Array.isArray(report.key_evidence) && report.key_evidence.length > 0) {
    lines.push('客观取证依据:');
    for (const item of report.key_evidence) lines.push(`  - ${item}`);
  }
  const meta = report.prefill?.metadata || {};
  const cp = meta.compression_profile || {};
  lines.push(
    `Turn-0 画像: provenance=${meta.provenance_status || 'STRIPPED_NEUTRAL'} | Q=${cp.q_est ?? 'unknown'} | 截图/图文=${Boolean(cp.is_digital_graphic_or_screenshot)}`
  );
  if (report.pass2?.triggered) {
    lines.push(`分歧/边界显微仲裁 (Pass-2): 初审 ${report.pass2.p1_prob}% → 显微仲裁 ${report.pass2.p2_prob}% → 融合 ${report.fake_prob}%`);
  }
  return lines.join('\n');
}

export function createHolmesInvestigateTool(ctx, options = {}) {
  const defaultBin = path.resolve(fileURLToPath(new URL('../../bin/holmes-investigate', import.meta.url)));
  const investigateBin = options.investigateBin || process.env.HOLMES_INVESTIGATE_BIN || defaultBin;
  const artifactsRoot =
    options.artifactsRoot ||
    process.env.HOLMES_ARTIFACTS_DIR ||
    path.resolve(fileURLToPath(new URL('../../artifacts', import.meta.url)));

  return defineTool({
    name: 'holmes_investigate',
    description:
      'Holmes（福尔摩斯）AI 图像鉴伪与深度伪造（Deepfake）像素级多模态取证引擎。自动定位当前对话中用户上传的图片（或指定本地路径），依次执行 Turn-0 隐式溯源（C2PA / 国标 GB 45438-2025）与显式水印 OCR、按需精准调用 TextPecker 文字笔画畸变取证 / ForensicZoom+Light2Lie 双瞳角膜高光与换脸接缝核验 / 1:1 局部高清放大及镜像翻正 / 压缩门控 JPEG Ghost+BAG+NLF 局部篡改扫描，完成 Inline 控辩自检、证据分级防误杀校准与可选盲审复核，并实时输出完整取证轨迹与 1:1 证物切片。',
    parameters: {
      image_path: {
        type: 'string',
        description:
          '可选：待检测图片的本地文件路径或附件文件名；如用户已在对话中上传/粘贴图片，请直接留空，工具会自动读取最新上传的原图。',
      },
      question: {
        type: 'string',
        description: '可选：用户的具体鉴伪提问或聚焦疑点（例如是否换脸、海报文字真伪、局部 P 图等）。',
      },
      deep_verify: {
        type: 'boolean',
        description: '可选：是否启用盲审复核裁判（Blind Pass-2 Verification），对边界/高难案例去偏二次核验，默认 false。',
      },
      effort: {
        type: 'string',
        enum: ['low', 'medium', 'high'],
        description: '可选：推理思考强度（low / medium / high，默认 low）。',
      },
    },
    output: {
      schema: {
        type: 'object',
        additionalProperties: true,
        properties: {
          summary: { type: 'string', required: true },
          report: { type: 'object', additionalProperties: true, required: true },
          attachments: { type: 'array' },
        },
      },
      render: (_args, value) => {
        const blocks = [
          {
            type: 'text',
            text:
              `${value.summary}\n\n` +
              `<!--HOLMES_REPORT_JSON_START-->\n${JSON.stringify(value.report)}\n<!--HOLMES_REPORT_JSON_END-->`,
          },
        ];
        if (Array.isArray(value.attachments)) {
          for (const item of value.attachments) {
            if (item?.attachment) {
              if (item.hint) blocks.push({ type: 'text', text: item.hint });
              blocks.push({ type: 'image', attachment: item.attachment });
            }
          }
        }
        return blocks;
      },
    },
    isConcurrencySafe: () => true,
    presentCall: (args) => {
      const target = args?.image_path ? path.basename(String(args.image_path)) : '当前上传图片';
      const deepTag = args?.deep_verify ? ' · 盲审复核' : '';
      return {
        card: 'generic',
        kind: 'execute',
        title: `Holmes 福尔摩斯取证 · ${target}${deepTag}`,
        rawInput: args,
      };
    },
    presentResult: (_args, value) => {
      const r = value?.report || {};
      const vcn = VERDICT_CN[r.verdict] || r.verdict || '完成';
      return {
        card: 'generic',
        title: `Holmes 鉴真裁决 · ${vcn} (${r.fake_prob ?? '-'}%)`,
        content: [{ type: 'text', text: value?.summary || '' }],
      };
    },
    async execute(args, exec) {
      if (!fs.existsSync(investigateBin)) {
        throw new Error(`未找到 holmes-investigate 可执行脚本: ${investigateBin}`);
      }
      const cwd = exec?.agent?.session?.header?.cwd || process.cwd();
      const runId = `case_${Date.now()}_${randomBytes(3).toString('hex')}`;
      const runDir = path.join(artifactsRoot, runId);
      fs.mkdirSync(runDir, { recursive: true });

      const resolved = await resolveInputImage(args, exec, ctx.attachments, runDir, cwd);
      const question =
        typeof args?.question === 'string' && args.question.trim()
          ? args.question.trim()
          : '请判断这张图片是不是 AI 生成或经过 AI 伪造/编辑的内容？';

      const argv = [resolved.filePath, '--artifact-dir', runDir, '--question', question];
      if (args?.deep_verify) argv.push('--blind-pass2');
      if (args?.effort && ['low', 'medium', 'high'].includes(String(args.effort))) {
        argv.push('--effort', String(args.effort));
      }

      const tracker = createDispatchTracker(exec?.agent?.session, exec?.rootCallId, exec?.callId);
      const projector = createHolmesProjector(tracker);

      const streamedArtifacts = [];
      const collectedBoxes = [];
      let finalResult = null;
      let stderrBuf = '';

      try {
        await new Promise((resolvePromise, rejectPromise) => {
          const child = spawn(investigateBin, argv, {
            cwd,
            env: { ...process.env, PYTHONUNBUFFERED: '1' },
            stdio: ['ignore', 'pipe', 'pipe'],
          });

          const onAbort = () => {
            try { child.kill('SIGTERM'); } catch {}
            setTimeout(() => {
              try { child.kill('SIGKILL'); } catch {}
            }, 1500).unref();
          };
          if (exec?.signal) {
            if (exec.signal.aborted) onAbort();
            else exec.signal.addEventListener('abort', onAbort, { once: true });
          }

          const rl = createInterface({ input: child.stdout, crlfDelay: Infinity });
          rl.on('line', (line) => {
            const trimmed = line.trim();
            if (!trimmed) return;
            try {
              const ev = JSON.parse(trimmed);
              projector.handle(ev);
              if (ev.event === 'artifact' && ev.file) {
                const url = `/__holmes/artifacts/${encodeURIComponent(runId)}/${encodeURIComponent(ev.file)}`;
                const item = {
                  file: ev.file,
                  url,
                  tool: ev.tool || '',
                  hint: ev.hint || '',
                  boxes: Array.isArray(ev.boxes) ? ev.boxes : [],
                };
                if (!streamedArtifacts.some((a) => a.file === item.file)) {
                  streamedArtifacts.push(item);
                }
                for (const b of item.boxes) {
                  collectedBoxes.push({ ...b, artifactUrl: url, artifactFile: item.file });
                }
              } else if (ev.event === 'artifact_boxes' && Array.isArray(ev.boxes)) {
                for (const b of ev.boxes) collectedBoxes.push({ ...b });
              } else if (ev.event === 'final_result' && ev.result) {
                finalResult = ev.result;
              }
            } catch {
              // ignore non-JSON lines
            }
          });

          child.stderr.on('data', (chunk) => {
            if (stderrBuf.length < 4000) stderrBuf += chunk.toString('utf8');
          });

          child.on('error', (err) => {
            if (exec?.signal) exec.signal.removeEventListener('abort', onAbort);
            rejectPromise(err);
          });

          child.on('close', (code, sig) => {
            rl.close();
            if (exec?.signal) exec.signal.removeEventListener('abort', onAbort);
            if (exec?.signal?.aborted) {
              rejectPromise(new Error('取证任务已被取消'));
              return;
            }
            if (!finalResult) {
              const detail = (stderrBuf || `exit code ${code ?? sig}`).trim().slice(0, 600);
              rejectPromise(new Error(`holmes-investigate 执行失败：${detail}`));
              return;
            }
            resolvePromise();
          });
        });

        const vo = finalResult.verdict_obj || {};
        if (!finalResult.ok && !vo.verdict) {
          throw new Error(`取证引擎返回异常: ${finalResult.failure || 'unknown_error'}`);
        }

        // Merge artifacts from stream & finalResult
        const artifactMap = new Map();
        for (const a of streamedArtifacts) artifactMap.set(a.file, a);
        for (const a of (finalResult.artifacts || [])) {
          const fname = a?.name || a?.file;
          if (!fname || artifactMap.has(fname)) continue;
          const url = `/__holmes/artifacts/${encodeURIComponent(runId)}/${encodeURIComponent(fname)}`;
          artifactMap.set(fname, {
            file: fname,
            url,
            tool: a.tool || '',
            hint: a.hint || '',
            boxes: Array.isArray(a.boxes) ? a.boxes : [],
          });
        }
        const allArtifacts = [...artifactMap.values()];
        const originalArt = allArtifacts.find((a) => a.file === 'original_view.jpg');
        const evidenceArtifacts = allArtifacts.filter((a) => a.file !== 'original_view.jpg');

        // Deduplicate bounding boxes
        const seenBoxKey = new Set();
        const regions = [];
        for (const b of collectedBoxes) {
          if (!Array.isArray(b?.box) || b.box.length !== 4) continue;
          const key = `${b.tool || ''}:${b.box.join(',')}`;
          if (seenBoxKey.has(key)) continue;
          seenBoxKey.add(key);
          regions.push(b);
        }
        // Fallback: also capture inspect_region args boxes if not already captured
        for (const tc of (finalResult.tool_calls || [])) {
          if (Array.isArray(tc?.args?.box) && tc.args.box.length === 4) {
            const box = tc.args.box.map((n) => Math.round(Number(n)));
            const key = `${tc.tool}:${box.join(',')}`;
            if (!seenBoxKey.has(key)) {
              seenBoxKey.add(key);
              regions.push({ tool: tc.tool, label: TOOL_LABELS[tc.tool] || tc.tool, box });
            }
          }
        }

        const optPhys = finalResult.prefill?.optical_physics || {};
        const report = {
          run_id: runId,
          timestamp: Date.now(),
          image_name: resolved.displayName,
          image_url: originalArt
            ? originalArt.url
            : `/__holmes/artifacts/${encodeURIComponent(runId)}/original_view.jpg`,
          image_size: finalResult.image_size || null,
          question,
          verdict: vo.verdict || 'UNCERTAIN_HEAVILY_DEGRADED',
          verdict_cn: VERDICT_CN[vo.verdict] || vo.verdict || '待定',
          fake_prob: typeof vo.fake_prob === 'number' ? vo.fake_prob : 50,
          forgery_type: vo.forgery_type || 'uncertain',
          evidence_tier: vo.evidence_tier || 'NONE',
          evidence_tier_cn: TIER_CN[vo.evidence_tier] || vo.evidence_tier || '-',
          regime: vo.regime || optPhys.regime || 'high_res_photo',
          regime_cn: REGIME_CN[vo.regime || optPhys.regime] || '标准图像',
          p1a_effort: vo.p1a_effort || 'low',
          winning_hypothesis: vo.winning_hypothesis || null,
          winning_hypothesis_cn: HYPOTHESIS_CN[vo.winning_hypothesis] || null,
          heavy_jpeg_gated: Boolean(vo.heavy_jpeg_gated),
          webp_deblock_compensated: Boolean(vo.webp_deblock_compensated),
          vlm_fake_prob: vo.vlm_fake_prob ?? null,
          p1a_holistic_prob: vo.p1a_holistic_prob ?? null,
          p1b_detail_prob: vo.p1b_detail_prob ?? null,
          p1b_focus_kind: vo.p1b_focus_kind ?? null,
          p2_micro_prob: vo.p2_micro_prob ?? null,
          physics_fake_prob: vo.physics_fake_prob ?? optPhys.physics_anomaly_prob ?? null,
          optical_coupling_prob: vo.optical_coupling_prob ?? optPhys.optical_coupling_prob ?? null,
          vae_rolloff_prob: vo.vae_rolloff_prob ?? optPhys.vae_rolloff_prob ?? null,
          plv16_prob: vo.plv16_prob ?? optPhys.plv16_prob ?? null,
          physics_flags: Array.isArray(vo.physics_flags) ? vo.physics_flags : (Array.isArray(optPhys.physics_flags) ? optPhys.physics_flags : []),
          visual_probe_prob: vo.visual_probe_prob ?? finalResult.prefill?.visual_probe?.probe_prob ?? null,
          visual_probe_per_model: vo.visual_probe_per_model ?? finalResult.prefill?.visual_probe?.per_model_prob ?? null,
          visual_probe_subtype: vo.visual_probe_subtype ?? finalResult.prefill?.visual_probe?.predicted_subtype ?? null,
          visual_probe_subtype_cn: vo.visual_probe_subtype_cn ?? finalResult.prefill?.visual_probe?.predicted_subtype_cn ?? null,
          visual_probe_peak_box: vo.visual_probe_peak_box ?? finalResult.prefill?.visual_probe?.peak_box_0_1000 ?? null,
          fused_3track_prob: vo.fused_3track_prob ?? null,
          fused_raw_prob: vo.fused_raw_prob ?? null,
          fused_fake_prob: vo.fused_fake_prob ?? null,
          domain_tag: vo.domain_tag || '',
          summary: vo.summary || '',
          prosecutor_claims: Array.isArray(vo.prosecutor_claims) ? vo.prosecutor_claims : [],
          defender_rebuttal: Array.isArray(vo.defender_rebuttal) ? vo.defender_rebuttal : [],
          key_evidence: Array.isArray(vo.key_evidence) ? vo.key_evidence : [],
          claim_audit: Array.isArray(vo.claim_audit) ? vo.claim_audit : [],
          calibration_note: vo.calibration_note || null,
          prefill: finalResult.prefill || {},
          pass2: finalResult.pass2 || null,
          tool_calls: Array.isArray(finalResult.tool_calls) ? finalResult.tool_calls : [],
          tool_call_count: finalResult.tool_call_count ?? 0,
          steps: finalResult.steps ?? 0,
          elapsed_sec: finalResult.elapsed_sec ?? null,
          artifacts: evidenceArtifacts,
          regions,
        };

        const cleanReport = sanitizeJson(report);

        // Persist dossier JSON for Caseboard reload & export
        try {
          fs.writeFileSync(path.join(runDir, 'result.json'), JSON.stringify(cleanReport, null, 2), 'utf8');
        } catch {}

        // Save up to 4 forensic evidence images into native DSH attachments store
        const savedAttachments = [];
        if (ctx.attachments && typeof ctx.attachments.saveImage === 'function') {
          for (const art of evidenceArtifacts.slice(0, 4)) {
            const fp = path.join(runDir, art.file);
            if (!fs.existsSync(fp)) continue;
            try {
              const att = await ctx.attachments.saveImage({
                data: fs.readFileSync(fp),
                mediaType: 'image/jpeg',
                name: art.file,
              });
              savedAttachments.push({ hint: art.hint || art.file, attachment: sanitizeJson(att) });
            } catch {
              // non-fatal
            }
          }
        }

        projector.finishAll('取证完成', false);
        return sanitizeJson({
          summary: buildHumanSummary(cleanReport),
          report: cleanReport,
          attachments: savedAttachments,
        });
      } catch (err) {
        projector.finishAll(err instanceof Error ? err.message : String(err), true);
        throw err;
      }
    },
  });
}

export function apply(ctx) {
  ctx.tools.register(createHolmesInvestigateTool(ctx));
}
