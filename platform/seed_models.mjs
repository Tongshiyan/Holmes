#!/usr/bin/env node
/**
 * Idempotent Holmes profile seeder for `$DSH_HOME/profiles/web/`:
 * 1. `cordis.patch.yml`: seeds standalone editable OpenAI-compatible provider (`qwen-holmes`)
 *    with ZERO proprietary cloud/SSO coupling. Users remain free to add OpenAI/Anthropic/vLLM
 *    endpoints directly inside Settings -> Models.
 * 2. `package.json` + `pnpm-workspace.yaml`: enables curated offline-safe official DSH bundles
 *    (inspector/trajectory, session search, session titles, terminal).
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

export const HOLMES_OPTIONAL_BUNDLES = [
  '@deepseek-ai/dsh-experimental-inspector-profile',
  '@deepseek-ai/dsh-experimental-session-search',
  '@deepseek-ai/dsh-experimental-session-titles-bundle',
  '@deepseek-ai/dsh-experimental-terminal-bundle',
];

export const DEFAULT_WEB_BUNDLES = [
  '@deepseek-ai/dsh-base',
  '@deepseek-ai/dsh-web-app',
  ...HOLMES_OPTIONAL_BUNDLES,
];

const PROFILE_PNPM_WORKSPACE = `packages:
  - .

nodeLinker: hoisted
autoInstallPeers: false
`;

import { fileURLToPath } from 'node:url';

function loadYamlModule() {
  const localRt = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'runtime');
  const candidates = [
    path.join(process.env.REVIEW_DSH_RT || localRt, 'node_modules', 'js-yaml'),
    path.join('/opt/review-dsh-runtime', 'node_modules', 'js-yaml'),
    'js-yaml',
  ];
  const req = createRequire(import.meta.url);
  for (const mod of candidates) {
    try {
      return req(mod);
    } catch {
      // try next
    }
  }
  throw new Error('Unable to load js-yaml from REVIEW_DSH_RT or local node_modules');
}

export function buildDefaultProviders(env = process.env) {
  const qwenBaseURL = env.LLM_BASE_URL || env.QWEN_BASE_URL || 'https://api.openai.com/v1';
  const defaultModelId = env.LLM_MODEL || env.HOLMES_MODEL || env.AIGC_MODEL || 'Qwen/Qwen3-VL';
  return {
    'qwen-holmes': {
      apiKeyEnv: 'QWEN_API_KEY',
      api: 'openai-completions',
      baseURL: qwenBaseURL,
      retryPolicy: {
        mode: 'normal',
        maxRetries: 2,
      },
      compat: {
        supportsDeveloperRole: false,
        maxTokensField: 'max_tokens',
        thinkingFormat: 'openai',
        supportsReasoningEffort: true,
      },
      models: [
        {
          id: defaultModelId,
          name: defaultModelId,
          input: ['text', 'image'],
          reasoningEfforts: { off: null, low: 'low', medium: 'medium', high: 'high' },
          contextWindow: 262144,
          maxTokens: 8192,
        },
      ],
    },
  };
}

export function seedWebProfileModels({ dshHome, env = process.env } = {}) {
  const yaml = loadYamlModule();
  const homeDir = dshHome || env.DSH_HOME || path.resolve(process.cwd(), '.dsh-home');
  const profileDir = path.join(homeDir, 'profiles', 'web');
  const patchPath = path.join(profileDir, 'cordis.patch.yml');
  const markerPath = path.join(profileDir, '.holmes-models-seeded-v1');

  fs.mkdirSync(profileDir, { recursive: true });

  let entries = [];
  if (fs.existsSync(patchPath)) {
    const raw = fs.readFileSync(patchPath, 'utf8').trim();
    if (raw) {
      const parsed = yaml.load(raw);
      if (Array.isArray(parsed)) entries = parsed;
    }
  }

  const alreadySeeded = fs.existsSync(markerPath);
  const defaults = buildDefaultProviders(env);
  const defaultModelId = env.LLM_MODEL || env.HOLMES_MODEL || env.AIGC_MODEL || 'Qwen/Qwen3-VL';
  let changed = false;

  const llmEntry = entries.find((e) => e && typeof e === 'object' && e.id === 'llm-pi-ai');
  if (!llmEntry) {
    entries.push({
      id: 'llm-pi-ai',
      name: '@deepseek-ai/dsh-llm-pi-ai',
      config: { providers: defaults },
    });
    changed = true;
  } else if (!alreadySeeded) {
    llmEntry.config = llmEntry.config || {};
    llmEntry.config.providers = llmEntry.config.providers || {};
    if (!Object.prototype.hasOwnProperty.call(llmEntry.config.providers, 'qwen-holmes')) {
      llmEntry.config.providers['qwen-holmes'] = defaults['qwen-holmes'];
      changed = true;
    }
  }

  const defaultModelEntry = entries.find((e) => e && typeof e === 'object' && e.id === 'agent-default-model');
  if (!defaultModelEntry) {
    entries.push({
      id: 'agent-default-model',
      name: '@deepseek-ai/dsh-agent-default-model',
      config: { provider: 'qwen-holmes', model: defaultModelId },
    });
    changed = true;
  } else if (!alreadySeeded) {
    defaultModelEntry.config = { provider: 'qwen-holmes', model: defaultModelId };
    changed = true;
  }

  if (changed || !fs.existsSync(patchPath)) {
    const header =
      '# Holmes profile patch layer (user-editable via Settings -> Models).\n' +
      '# API keys are stored write-only in $DSH_HOME/.credentials.yaml and never written here.\n';
    const body = yaml.dump(entries, { lineWidth: 120, noRefs: true });
    const tmp = `${patchPath}.${process.pid}.${Date.now()}.tmp`;
    fs.writeFileSync(tmp, header + body, 'utf8');
    fs.renameSync(tmp, patchPath);
  }

  if (!alreadySeeded) {
    fs.writeFileSync(markerPath, 'v1\n', 'utf8');
  }

  return { patchPath, changed, entriesCount: entries.length };
}

export function seedWebProfileBundles({ dshHome, env = process.env } = {}) {
  const homeDir = dshHome || env.DSH_HOME || path.resolve(process.cwd(), '.dsh-home');
  const profileDir = path.join(homeDir, 'profiles', 'web');
  const manifestPath = path.join(profileDir, 'package.json');
  const workspacePath = path.join(profileDir, 'pnpm-workspace.yaml');
  const markerPath = path.join(profileDir, '.holmes-bundles-seeded-v1');

  fs.mkdirSync(profileDir, { recursive: true });

  if (!fs.existsSync(workspacePath)) {
    fs.writeFileSync(workspacePath, PROFILE_PNPM_WORKSPACE, 'utf8');
  }

  const alreadySeeded = fs.existsSync(markerPath);
  const manifestExists = fs.existsSync(manifestPath);

  if (alreadySeeded && manifestExists) {
    let existingBundles = [];
    try {
      const existing = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
      if (Array.isArray(existing?.dsh?.profile?.bundles)) {
        existingBundles = existing.dsh.profile.bundles;
      }
    } catch {
      // ignore
    }
    return { manifestPath, changed: false, bundles: existingBundles };
  }

  let manifest = null;
  if (manifestExists) {
    try {
      const parsed = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));
      if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
        manifest = parsed;
      }
    } catch {
      manifest = null;
    }
  }

  let changed = false;
  if (!manifest) {
    manifest = {
      name: 'dsh-profile-web',
      private: true,
      dependencies: {},
      dsh: {
        profile: {
          bundles: [...DEFAULT_WEB_BUNDLES],
        },
      },
    };
    changed = true;
  } else {
    manifest.name = manifest.name || 'dsh-profile-web';
    manifest.private = manifest.private ?? true;
    manifest.dependencies = manifest.dependencies && typeof manifest.dependencies === 'object' ? manifest.dependencies : {};
    manifest.dsh = manifest.dsh && typeof manifest.dsh === 'object' ? manifest.dsh : {};
    manifest.dsh.profile = manifest.dsh.profile && typeof manifest.dsh.profile === 'object' ? manifest.dsh.profile : {};
    const current = Array.isArray(manifest.dsh.profile.bundles) ? [...manifest.dsh.profile.bundles] : [];
    const next = [...current];
    for (const bundle of DEFAULT_WEB_BUNDLES) {
      if (!next.includes(bundle)) {
        next.push(bundle);
        changed = true;
      }
    }
    manifest.dsh.profile.bundles = next;
  }

  if (changed || !manifestExists) {
    const tmp = `${manifestPath}.${process.pid}.${Date.now()}.tmp`;
    fs.writeFileSync(tmp, JSON.stringify(manifest, null, 2) + '\n', 'utf8');
    fs.renameSync(tmp, manifestPath);
  }

  if (!alreadySeeded) {
    fs.writeFileSync(markerPath, 'v1\n', 'utf8');
  }

  return { manifestPath, changed, bundles: manifest.dsh.profile.bundles };
}

export function seedHolmesWebProfile({ dshHome, env = process.env } = {}) {
  const models = seedWebProfileModels({ dshHome, env });
  const bundles = seedWebProfileBundles({ dshHome, env });
  return { models, bundles };
}

if (import.meta.url === `file://${process.argv[1]}`) {
  seedHolmesWebProfile();
}
