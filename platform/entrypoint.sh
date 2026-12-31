#!/usr/bin/env sh
set -eu

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
export HOLMES_ROOT="${HOLMES_ROOT:-${SCRIPT_DIR}}"
DEFAULT_ENGINE_DIR="$(cd "${HOLMES_ROOT}/../engine" 2>/dev/null && pwd || echo "/opt/holmes-engine")"
DEFAULT_RUNTIME_DIR="$(cd "${HOLMES_ROOT}/../runtime" 2>/dev/null && pwd || echo "/opt/review-dsh-runtime")"

export HOLMES_ENGINE_DIR="${HOLMES_ENGINE_DIR:-${DEFAULT_ENGINE_DIR}}"
export HOLMES_WORKSPACE="${HOLMES_WORKSPACE:-${HOLMES_ROOT}/workspace}"
export HOLMES_ARTIFACTS_DIR="${HOLMES_ARTIFACTS_DIR:-${HOLMES_ROOT}/artifacts}"
export HOLMES_DEMOS_DIR="${HOLMES_DEMOS_DIR:-${HOLMES_ROOT}/demos}"
export DSH_HOME="${DSH_HOME:-${HOLMES_ROOT}/.dsh-home}"
export HOME="${HOME:-/tmp/holmes-user-home}"

# Container / read-only rootfs fallbacks
if [ ! -w "$(dirname "${DSH_HOME}")" ] && [ ! -w "${DSH_HOME}" ]; then
  export DSH_HOME="/tmp/holmes-home"
fi
if [ ! -w "$(dirname "${HOLMES_ARTIFACTS_DIR}")" ] && [ ! -w "${HOLMES_ARTIFACTS_DIR}" ]; then
  export HOLMES_ARTIFACTS_DIR="/tmp/holmes-artifacts"
fi
if [ ! -w "${HOME}" ]; then
  export HOME="/tmp/holmes-user-home"
fi
if [ ! -w "$(dirname "${HOLMES_WORKSPACE}")" ] && [ ! -w "${HOLMES_WORKSPACE}" ]; then
  export HOLMES_WORKSPACE="/tmp/holmes-workspace"
fi

if [ -z "${REVIEW_DSH_RT:-}" ]; then
  if [ -d "${DEFAULT_RUNTIME_DIR}/node_modules" ]; then
    export REVIEW_DSH_RT="${DEFAULT_RUNTIME_DIR}"
  else
    export REVIEW_DSH_RT="/opt/review-dsh-runtime"
  fi
fi

NODE_BIN="${HOLMES_NODE_BIN:-${AIGC_NODE:-}}"
if [ -z "${NODE_BIN}" ] || [ ! -x "${NODE_BIN}" ]; then
  if [ -x "/opt/node/bin/node" ]; then
    NODE_BIN="/opt/node/bin/node"
  else
    NODE_BIN="$(command -v node)"
  fi
fi

PY_BIN="${AIGC_PY:-}"
if [ -z "${PY_BIN}" ] || [ ! -x "${PY_BIN}" ]; then
  if [ -x "/opt/review-py/bin/python" ]; then
    PY_BIN="/opt/review-py/bin/python"
  else
    PY_BIN="$(command -v python3)"
  fi
fi

DSH_BIN="${HOLMES_DSH_BIN:-${REVIEW_DSH_RT}/node_modules/.bin/dsh}"

export AIGC_NODE="${NODE_BIN}"
export AIGC_PY="${PY_BIN}"
export HOLMES_NODE_BIN="${NODE_BIN}"
export HOLMES_DSH_BIN="${DSH_BIN}"
export HOLMES_INVESTIGATE_BIN="${HOLMES_INVESTIGATE_BIN:-${HOLMES_ROOT}/bin/holmes-investigate}"
export PATH="${HOLMES_ROOT}/bin:$(dirname "${PY_BIN}"):$(dirname "${NODE_BIN}"):${PATH}"

mkdir -p "${HOLMES_WORKSPACE}" "${HOLMES_ARTIFACTS_DIR}" "${DSH_HOME}/profiles/web/node_modules/@holmes" "${HOME}"

# Link Holmes Baker Street 221B UI + native forensics tool plugin into active DSH_HOME
ln -sfn "${HOLMES_ROOT}/brand-holmes" "${DSH_HOME}/profiles/web/node_modules/@holmes/dsh-client-ui-brand-holmes"

export HOLMES_HOST="${HOLMES_HOST:-0.0.0.0}"
export HOLMES_PORT="${HOLMES_PORT:-8080}"
export HOLMES_UPSTREAM_PORT="${HOLMES_UPSTREAM_PORT:-3880}"
export HOLMES_PATCH="${HOLMES_PATCH:-${HOLMES_ROOT}/workbench.yml}"

# OpenAI-compatible multimodal LLM settings (user-configurable via env or Settings -> Models)
export LLM_BASE_URL="${LLM_BASE_URL:-${QWEN_BASE_URL:-https://api.openai.com/v1}}"
export QWEN_BASE_URL="${QWEN_BASE_URL:-${LLM_BASE_URL}}"
export LLM_API_KEY="${LLM_API_KEY:-${QWEN_API_KEY:-}}"
export QWEN_API_KEY="${QWEN_API_KEY:-${LLM_API_KEY:-unused}}"
export LLM_MODEL="${LLM_MODEL:-${HOLMES_MODEL:-${AIGC_MODEL:-Qwen/Qwen3-VL}}}"
export HOLMES_MODEL="${HOLMES_MODEL:-${LLM_MODEL}}"
export AIGC_MODEL="${AIGC_MODEL:-${LLM_MODEL}}"
export DSH_TELEMETRY_DISABLED=1
export HOLMES_PROBE_THREADS="${HOLMES_PROBE_THREADS:-2}"
export HOLMES_PROBE_PORT="${HOLMES_PROBE_PORT:-18081}"
export HOLMES_PROBE_SERVER_URL="${HOLMES_PROBE_SERVER_URL:-http://127.0.0.1:${HOLMES_PROBE_PORT}/infer}"

if [ "${HOLMES_UNSET_PROXY:-0}" = "1" ]; then
  unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY || true
fi

# Preload Track-3/4 Dual-Encoder Effort W8A32 ONNX probe daemon once (if built in engine/assets/)
if [ -z "${HOLMES_PROBE_SERVER_DISABLE:-}" ] && [ -f "${HOLMES_ENGINE_DIR}/probe_server.py" ] && [ -f "${HOLMES_ENGINE_DIR}/assets/holmes_probe_clip_l336_336_w8a32.onnx" ]; then
  "${AIGC_PY}" -u "${HOLMES_ENGINE_DIR}/probe_server.py" &
fi

# Seed editable model providers & official DSH bundles
"${HOLMES_NODE_BIN}" "${HOLMES_ROOT}/seed_models.mjs"

cd "${HOLMES_WORKSPACE}"
exec "${HOLMES_NODE_BIN}" "${HOLMES_ROOT}/holmes-proxy.mjs"
