// Official DeepSeek Harness SDK bridge for standalone AIGC / Deepfake Image Forensics.
import fs from 'node:fs'
import { join } from 'node:path'
import { pathToFileURL, fileURLToPath } from 'node:url'
import { randomUUID } from 'node:crypto'

const root = fileURLToPath(new URL('.', import.meta.url))
const cwd = process.cwd()
const config = JSON.parse(fs.readFileSync('input.json', 'utf8'))
const model = process.env.LLM_MODEL || process.env.HOLMES_MODEL || process.env.AIGC_MODEL || 'Qwen/Qwen3-VL'
const run = process.env.REVIEW_DSH_RT
const paths = run
  ? ['/node_modules/@deepseek-ai/dsh-sdk-client/lib/index.js', '/node_modules/@deepseek-ai/dsh-tools/lib/index.js']
  : ['/packages/sdk/client/lib/index.js', '/packages/core/tools/lib/index.js']
const base = run || process.env.REVIEW_DSH_SOURCE
if (!base) throw Error('Missing REVIEW_DSH_RT or REVIEW_DSH_SOURCE')

const { DeepSeekHarness } = await import(pathToFileURL(base + paths[0]))
const plugin = join(root, 'tools.mjs')
const patch = fs
  .readFileSync(join(root, 'review.yml'), 'utf8')
  .replace('!!js process.env.AIGC_PLUGIN', JSON.stringify(plugin))
  .replaceAll('!!js process.env.AIGC_MODEL_ID', JSON.stringify(model))
fs.writeFileSync('runtime.yml', patch, { mode: 0o600 })

const llmBaseUrl = process.env.LLM_BASE_URL || process.env.QWEN_BASE_URL || 'https://api.openai.com/v1'
const llmApiKey = process.env.LLM_API_KEY || process.env.QWEN_API_KEY || 'unused'

const env = {
  HOME: cwd,
  PATH: process.env.PATH,
  LANG: 'en_US.UTF-8',
  TMPDIR: cwd,
  DSH_SYSTEM_PROMPT: config.system,
  DSH_TELEMETRY_DISABLED: '1',
  LLM_API_KEY: llmApiKey,
  QWEN_API_KEY: llmApiKey,
  LLM_BASE_URL: llmBaseUrl,
  QWEN_BASE_URL: llmBaseUrl,
  LLM_MODEL: model,
  AIGC_PY: process.env.AIGC_PY || 'python3',
  DSH_TOOLS_PATH: base + paths[1],
  AIGC_MODE: config.mode || 'agent',
  AIGC_ENABLED_TOOLS: (config.enabled_tools || []).join(','),
  AIGC_TOOL_BUDGET: String(config.tool_budget ?? 6),
  AIGC_PASS_DEADLINE_MS: String(config.deadline_ms || 120000),
  AIGC_IMAGE_PATH: config.raw_image_path,
  AIGC_VIEW_IMAGE_PATH: config.view_image_path,
  AIGC_ARTIFACT_DIR: process.env.AIGC_ARTIFACT_DIR || '',
}

const effort = config.effort || 'low'
const maxTokens = Number.isInteger(config.max_tokens) ? config.max_tokens : 3584
const passBudgetMs = Number(config.deadline_ms) || 120000
const reqTimeoutMs = Math.max(40000, Math.min(62000, Math.floor(passBudgetMs * 0.55)))

const sdk = new DeepSeekHarness({
  env,
  cwd,
  processCwd: cwd,
  dshHome: cwd,
  profile: 'sdk-minimal',
  provider: 'qwen-aigc',
  model,
  reasoningEffort: effort,
  maxTokens,
  patches: [join(cwd, 'runtime.yml')],
  initializeTimeoutMs: 30000,
  requestTimeoutMs: reqTimeoutMs,
})

const id = 'aigc-' + randomUUID()
function emit(o) {
  process.stdout.write(JSON.stringify(o) + '\n')
}

let steps = 0
const calls = new Map()
const route = new Set()
const artifactDir = (process.env.AIGC_ARTIFACT_DIR || '').trim()
let artifactLogOffset = 0

function flushArtifactEvents() {
  if (!artifactDir) return
  const logPath = join(artifactDir, '_artifacts.jsonl')
  try {
    if (!fs.existsSync(logPath)) return
    const stat = fs.statSync(logPath)
    if (stat.size <= artifactLogOffset) return
    const fd = fs.openSync(logPath, 'r')
    try {
      const buf = Buffer.alloc(stat.size - artifactLogOffset)
      fs.readSync(fd, buf, 0, buf.length, artifactLogOffset)
      artifactLogOffset = stat.size
      const lines = buf.toString('utf8').split('\n')
      for (const ln of lines) {
        const s = ln.trim()
        if (!s) continue
        try { emit(JSON.parse(s)) } catch {}
      }
    } finally {
      fs.closeSync(fd)
    }
  } catch {}
}

function onNotification(n) {
  const e = n.params?.event
  if (n.method !== 'session.event' || !e) return
  if (e.type === 'request/header') {
    emit({
      event: 'sampling',
      zero: e.data?.header?.config?.temperature === 0,
      effort: e.data?.header?.config?.reasoningEffort || effort,
    })
  }
  if (e.type === 'step/start') {
    emit({ step: ++steps })
    if (steps > 14) throw Error('step_limit')
  }
  if (e.type === 'assistant/message') {
    const source = e.data.message?.source
    if (source?.kind === 'model') {
      route.add(source.model)
      emit({ event: 'response', confirmed: source.model === model })
    }
    if (process.env.REVIEW_STREAM_THOUGHTS === '1') {
      const content = Array.isArray(e.data.message?.content) ? e.data.message.content : []
      let reasoning = content
        .filter(b => b && b.type === 'reasoning' && typeof b.text === 'string')
        .map(b => b.text)
        .join('')
        .trim()
      if (!reasoning && Array.isArray(e.data.stream)) {
        reasoning = e.data.stream
          .filter(r => r && r.type === 'reasoning-chunks' && Array.isArray(r.texts))
          .map(r => r.texts.join(''))
          .join('')
          .trim()
      }
      if (reasoning) emit({ event: 'thought', thought_step: steps, text: reasoning.slice(0, 8000) })
    }
  }
  if (e.type === 'tool/call') {
    const d = e.data
    let args = {}
    try { args = JSON.parse(d.arguments) || {} } catch {}
    const meta = { tool: d.name, call_id: String(d.callId || ''), args }
    calls.set(d.callId, meta)
    emit({ event: 'action', ...meta })
  }
  if (e.type === 'tool/result') {
    const m = e.data.message
    const hit = calls.get(m.toolCallId) || { tool: 'unknown' }
    const frames = (m.content || []).filter(x => x.type === 'image').length
    const firstTxt = (m.content || []).find(b => b.type === 'text')?.text || ''
    emit({
      event: m.isError ? 'tool_error' : 'tool_result',
      tool: hit.tool,
      call_id: hit.call_id,
      frames,
      preview: firstTxt.slice(0, 1200),
    })
    flushArtifactEvents()
  }
}

function parseVerdictJson(raw) {
  if (!raw) return null
  let s = String(raw).trim()
  s = s.replace(/^```(?:json)?\s*|\s*```$/g, '').trim()
  try {
    return JSON.parse(s)
  } catch {
    const m = s.match(/\{[\s\S]*\}/)
    if (m) {
      try { return JSON.parse(m[0]) } catch {}
    }
  }
  return null
}

try {
  emit({ session: id })
  await sdk.start()
  const session = sdk.session(id)
  const parts = [
    { type: 'text', text: config.prompt },
    { type: 'image', mimeType: 'image/jpeg', data: fs.readFileSync(config.view_image_path).toString('base64') },
  ]
  if (Array.isArray(config.extra_views)) {
    for (const v of config.extra_views) {
      if (v && v.file && fs.existsSync(v.file)) {
        parts.push({ type: 'text', text: v.hint || '[初检放大图]' })
        parts.push({ type: 'image', mimeType: 'image/jpeg', data: fs.readFileSync(v.file).toString('base64') })
      }
    }
  }
  if (config.tail) {
    parts.push({ type: 'text', text: config.tail })
  }
  let result = await session.run(parts, { onNotification })

  // Up to 2 repair turns if truncated or invalid JSON
  for (let attempt = 0; attempt < 2 && steps < 13; attempt++) {
    const parsed = result.finishReason === 'completed' ? parseVerdictJson(result.finalResponse) : null
    const valid =
      parsed &&
      typeof parsed === 'object' &&
      ['FULL_AI_GENERATED', 'REAL_WITH_LOCAL_AI_EDIT', 'LIKELY_REAL', 'UNCERTAIN_HEAVILY_DEGRADED'].includes(parsed.verdict) &&
      typeof parsed.fake_prob === 'number' &&
      parsed.fake_prob >= 0 &&
      parsed.fake_prob <= 100
    if (valid) break
    emit({ event: 'repair', attempt: attempt + 1, finishReason: result.finishReason })
    result = await session.run(
      '输出格式未满足 JSON 校验。禁止长思考，直接以 { 开头输出单行完整合法 JSON，必须包含字段：verdict（四选一：FULL_AI_GENERATED / REAL_WITH_LOCAL_AI_EDIT / LIKELY_REAL / UNCERTAIN_HEAVILY_DEGRADED）、fake_prob（0~100整数，越高越可能是AI伪造/编辑）、forgery_type（none / full_ai_gen / face_swap_or_reenact / local_ai_edit / uncertain）、key_evidence（字符串数组，2~5条客观依据）、summary（一句话结论）。',
      { onNotification }
    )
  }

  if (result.finishReason !== 'completed' || !route.has(model)) {
    throw Error(`model_or_run_failed:${result.finishReason}`)
  }
  flushArtifactEvents()
  emit({ final: result.finalResponse, model, steps })
} catch (e) {
  emit({ failure: e.message || e.name, steps })
  process.exitCode = 1
} finally {
  await sdk.close()
}
