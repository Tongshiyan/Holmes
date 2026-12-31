// Official DeepSeek Harness plugin for Holmes Standalone AIGC / Deepfake Image Forensics (v2).
// Pure lightweight CPU tools only — ZERO privately deployed or heavy neural models.
import { pathToFileURL, fileURLToPath } from 'node:url'
import { execFileSync } from 'node:child_process'
import fs from 'node:fs'
import path from 'node:path'

const { defineTool } = await import(pathToFileURL(process.env.DSH_TOOLS_PATH))

function extractBoxesFromToolPack(toolName, args, textStr) {
  const boxes = []
  const pushBox = (b, label) => {
    if (Array.isArray(b) && b.length === 4 && b.every(n => typeof n === 'number' && Number.isFinite(n))) {
      boxes.push({ box: b.map(n => Math.round(n)), label: label || toolName, tool: toolName })
    }
  }
  if (Array.isArray(args?.box)) pushBox(args.box, `${toolName} 放大选区`)
  try {
    const parsed = JSON.parse(String(textStr || ''))
    if (parsed && typeof parsed === 'object') {
      if (Array.isArray(parsed.box_norm)) pushBox(parsed.box_norm, `${toolName} 定位框`)
      if (Array.isArray(parsed.flagged_roi_box_norm)) pushBox(parsed.flagged_roi_box_norm, '局部篡改异常区 (JPEG/NLF)')
      if (Array.isArray(parsed.top_suspicious_texts)) {
        for (const item of parsed.top_suspicious_texts) {
          if (item && Array.isArray(item.box_norm)) {
            pushBox(item.box_norm, `文字 ${item.tag || ''} (${item.text || ''})`.trim())
          }
        }
      }
      if (Array.isArray(parsed.faces)) {
        for (const f of parsed.faces) {
          if (f && Array.isArray(f.box_norm)) pushBox(f.box_norm, '人脸与接缝区域')
        }
      }
      if (Array.isArray(parsed.faces_inspected)) {
        for (const f of parsed.faces_inspected) {
          if (f && Array.isArray(f.box_norm)) pushBox(f.box_norm, `人脸 #${f.face_index || 1} 与接缝区域`)
        }
      }
      if (parsed.primary_face && Array.isArray(parsed.primary_face.box_norm)) {
        pushBox(parsed.primary_face.box_norm, '主脸部区域')
      }
    }
  } catch {}
  return boxes
}

export const name = 'aigc-tools'
export const inject = ['tools', 'attachments']

export function apply(ctx) {
  const mode = process.env.AIGC_MODE || 'agent'
  const passStartMs = Date.now()
  const passBudgetMs = Number(process.env.AIGC_PASS_DEADLINE_MS) || 120000
  const maxTools = Number(process.env.AIGC_TOOL_BUDGET) || 3
  const enabledSet = new Set(
    (process.env.AIGC_ENABLED_TOOLS || '')
      .split(',')
      .map(s => s.trim())
      .filter(Boolean)
  )

  let preStepCount = 0
  let remainingBudget = maxTools
  let artifactSeq = 0
  const toolCounts = Object.create(null)
  const artifactDir = (process.env.AIGC_ARTIFACT_DIR || '').trim()

  ctx.on('agent/request', async (_payload, next) => {
    const base = await next()
    const remMs = passBudgetMs - (Date.now() - passStartMs)
    const cap = remMs <= 35000 ? 2560 : 3584
    const curMax = Number(base?.maxTokens || cap)
    return { ...base, temperature: 0, maxTokens: Math.min(curMax, cap) }
  })

  function downgradeEffort(agentObj, curSel) {
    try {
      if (curSel && curSel.reasoningEffort && curSel.reasoningEffort !== 'low' && curSel.reasoningEffort !== 'off') {
        curSel.reasoningEffort = 'low'
      }
      const mdl = agentObj?.model
      if (!mdl?.select) return
      const cur = curSel || mdl.current?.()
      if (cur && cur.provider && cur.model) {
        const curRec = mdl.current?.()
        if (!curRec || curRec.reasoningEffort !== 'low') {
          mdl.select({ provider: cur.provider, model: cur.model, reasoningEffort: 'low' })
        }
      }
    } catch {}
  }

  ctx.on('agent/pre-step', async function (payload, next) {
    preStepCount++
    const remMs = passBudgetMs - (Date.now() - passStartMs)
    if (remMs <= 45000 || preStepCount >= 4) {
      downgradeEffort(payload?.agent || this, payload?.modelSelection)
    }
    return await next()
  })

  ctx.on('agent/request-error', async function (payload, next) {
    downgradeEffort(payload?.agent || this, null)
    return await next()
  })

  if (mode !== 'agent' || enabledSet.size === 0) return

  function register(toolName, description, parameters, perToolMax = 2) {
    if (!enabledSet.has(toolName)) return
    ctx.tools.register(defineTool({
      name: toolName,
      description,
      parameters,
      output: {
        schema: { type: 'string' },
        render: (_, response) => {
          const { text, refs } = JSON.parse(response)
          return [
            { type: 'text', text },
            ...refs.flatMap(({ hint, attachment }) => [
              { type: 'text', text: hint },
              { type: 'image', attachment }
            ])
          ]
        }
      },
      async execute(args) {
        if (remainingBudget <= 0) {
          return JSON.stringify({
            text: '[BUDGET_CAPPED] 本次轻量取证预算已用完，请综合整图宏观印象与已有局部证据，立即输出最终完整合法 JSON！',
            refs: []
          })
        }
        const remMs = passBudgetMs - (Date.now() - passStartMs)
        if (remMs <= 26000) {
          return JSON.stringify({
            text: '[TIME_BUDGET_WRAP] 剩余时间紧张，停止追加工具，请立即输出最终合法 JSON！',
            refs: []
          })
        }
        if ((toolCounts[toolName] || 0) >= perToolMax) {
          return JSON.stringify({
            text: `[TOOL_CAPPED] 工具 ${toolName} 已达单图上限(${perToolMax}次)，请直接综合已有证据下结论。`,
            refs: []
          })
        }
        let pack
        try {
          pack = JSON.parse(
            execFileSync(
              process.env.AIGC_PY,
              ['-B', fileURLToPath(new URL('./gather.py', import.meta.url))],
              {
                input: JSON.stringify({ name: toolName, args: args || {} }),
                encoding: 'utf8',
                maxBuffer: 16000000,
                timeout: 24000,
                stdio: ['pipe', 'pipe', 'pipe']
              }
            )
          )
        } catch (err) {
          return JSON.stringify({
            text: `[TOOL_ERROR] 工具 ${toolName} 执行异常，请核对参数（坐标范围为0~1000）或直接综合其他证据判断。`,
            refs: []
          })
        }
        if (pack && typeof pack.error === 'string' && pack.error) {
          return JSON.stringify({ text: `[TOOL_ERROR] ${pack.error}`, refs: [] })
        }
        remainingBudget--
        toolCounts[toolName] = (toolCounts[toolName] || 0) + 1
        const refs = []
        const extractedBoxes = extractBoxesFromToolPack(toolName, args, pack.text)
        const views = pack.views || []
        for (let vi = 0; vi < views.length; vi++) {
          const v = views[vi]
          const buf = Buffer.from(v.data, 'base64')
          if (artifactDir) {
            try {
              fs.mkdirSync(artifactDir, { recursive: true })
              const baseStem = String(v.name || `view_${vi}`).replace(/[^a-zA-Z0-9._-]/g, '_').replace(/\.jpg$/i, '')
              const outName = `step${++artifactSeq}_${toolName}_${baseStem}.jpg`
              fs.writeFileSync(path.join(artifactDir, outName), buf)
              fs.appendFileSync(
                path.join(artifactDir, '_artifacts.jsonl'),
                JSON.stringify({
                  event: 'artifact',
                  tool: toolName,
                  file: outName,
                  hint: v.hint || '',
                  boxes: vi === 0 ? extractedBoxes : []
                }) + '\n'
              )
            } catch {}
          }
          const attachment = await ctx.attachments.saveImage({
            data: buf,
            mediaType: 'image/jpeg',
            name: v.name.replace(/\.jpg$/, '') + '.jpg'
          })
          refs.push({ hint: v.hint, attachment })
        }
        if (artifactDir && views.length === 0 && extractedBoxes.length > 0) {
          try {
            fs.mkdirSync(artifactDir, { recursive: true })
            fs.appendFileSync(
              path.join(artifactDir, '_artifacts.jsonl'),
              JSON.stringify({ event: 'artifact_boxes', tool: toolName, boxes: extractedBoxes }) + '\n'
            )
          } catch {}
        }
        return JSON.stringify({ text: pack.text, refs })
      }
    }))
  }

  register(
    'inspect_metadata_and_compression',
    '解析原始二进制元数据与压缩画像（C2PA、国标GB 45438-2025/TC260、相机EXIF、盲估JPEG质量q_est与4:2:0色度抽样、截图/平面设计识别）。',
    {},
    1
  )

  register(
    'scan_watermarks_and_ocr',
    '对图片四角与底边中段执行1:1裁剪与增强OCR，检测显式AI生成角标/水印（豆包AI、即梦AI、可灵AI、通义万相、AI生成等）并区分普通社交水印。',
    {},
    1
  )

  register(
    'inspect_text_anomalies',
    '【TextPecker文字笔画取证，抗JPEG重压】自动扫描全图>=16px可读文字，按笔画宽度变异度与高梯度低OCR置信度排序，返回最可疑的Top-4文字1:1/2x高清拼板(T1..T4)。专用于一键区分真实商业海报/实拍招牌/C4D渲染 vs AI伪汉字/融化错拼小字！',
    {},
    1
  )

  register(
    'inspect_face_and_boundary',
    '【ForensicZoom+Light2Lie人脸生物特征与接缝取证，抗JPEG重压】用轻量YuNet定位主脸与5个关键点，单次返回「3x双眼角膜反光高光并排特写 + 2x口齿特写 + 1:1发际线/耳廓/下颌/脖颈接缝」高清拼板，并计算脸周锐度比/Wavelet噪声比/脸颈色差与2D人脸-背景光照方位角差。',
    {},
    1
  )

  register(
    'inspect_region',
    '对指定局部区域进行1:1无损高清放大（支持缩放、增强、旋转与水平镜像翻转还原），返回红框定位图与高清特写。专用于核查手指解剖、首饰/拉链、倒影/镜面反字（镜子自拍可设 flip_horizontal=true 还原后再读！）或疑似局部篡改边界。',
    {
      box: {
        type: 'array',
        items: { type: 'number' },
        required: true,
        description: '千分位坐标 [x1, y1, x2, y2]，范围 0~1000（x1<x2 且 y1<y2）'
      },
      rotate: { type: 'number', description: '可选顺时针旋转：0(默认)、90、180、270' },
      flip_horizontal: { type: 'boolean', description: '可选水平镜像翻转（专门用于把镜子自拍里左右反转的文字翻正后再核查！）' },
      zoom: { type: 'number', description: '放大倍率 1~4，默认 2' },
      enhance: {
        type: 'string',
        description: '画质增强：none(默认)、contrast(对比度增强)、brighten(暗部提亮)、invert(反色)、deblur(锐化小字)'
      }
    },
    2
  )

  register(
    'read_panels',
    '仅用于多格拼图/长截图/极密集海报：将原图切分为2x2四宫格或3条带高清分片。普通单幅照片勿盲目调用以免丢失整体视角。',
    {
      layout: {
        type: 'string',
        description: '切分方式：grid(默认2x2)、vertical(上下3片)、horizontal(左右3片)'
      },
      rotate: { type: 'number', description: '可选顺时针旋转：0、90、180、270' }
    },
    1
  )

  register(
    'analyze_local_tamper_signals',
    '【压缩门控局部篡改扫描】专门用于怀疑「实拍底图被局部AI消除/AI P图/换脸拼接」时执行多质量JPEG Ghost、8x8块网格相位错位(BAG)、Wavelet HH1-MAD局部NLF噪声聚类与去JPEG谐波FFT频谱探测；自动对截图/平面海报关闭门控防误杀，仅在发现高置信局部异常(Z>3.5)时附带该区域1:1原图特写。注意：未检出局部异常不代表不是全图AI生成！',
    {
      box: {
        type: 'array',
        items: { type: 'number' },
        description: '可选千分位坐标 [x1, y1, x2, y2] 聚焦局部检查，省略则扫全图'
      }
    },
    1
  )
}
