# Production container image for Holmes（福尔摩斯 221B）— AI Image & Deepfake Forensics Agent + Standalone Web Platform
# Engine: v33 (7-View Multi-Scale 2D Dihedral M-M_EE Odd-8 + PLV-16 + YuNet Face X-Ray + Parallel 2-View MLLM)
# Uses standard public registries only (Docker Hub python:3.11-slim, nodejs.org, npmjs.org, PyPI).

ARG PYTHON_IMAGE=python:3.11-slim
ARG NODE_VERSION=24.18.0
ARG NODE_SHA256=55aa7153f9d88f28d765fcdad5ae6945b5c0f98a36881703817e4c450fa76742
ARG NPM_REGISTRY=https://registry.npmjs.org
ARG PIP_INDEX_URL=https://pypi.org/simple

FROM ${PYTHON_IMAGE} AS final
ARG NODE_VERSION
ARG NODE_SHA256
ARG NPM_REGISTRY
ARG PIP_INDEX_URL

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    LANG=C.UTF-8 \
    LC_ALL=C.UTF-8 \
    REVIEW_DSH_RT=/opt/review-dsh-runtime \
    HOLMES_ROOT=/opt/holmes \
    HOLMES_ENGINE_DIR=/opt/holmes-engine \
    HOLMES_WORKSPACE=/workspace \
    DSH_HOME=/data/holmes-home \
    HOLMES_ARTIFACTS_DIR=/data/holmes-artifacts \
    AIGC_NODE=/opt/node/bin/node \
    AIGC_PY=/opt/review-py/bin/python \
    DSH_TELEMETRY_DISABLED=1 \
    HOLMES_PORT=8080 \
    PATH="/opt/holmes/bin:/opt/review-py/bin:/opt/node/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"

# System runtime libraries for OpenCV headless, Pillow/HEIF/WebP, RapidOCR, and healthcheck curl
RUN set -eux; \
    apt-get update && apt-get install -y --no-install-recommends \
        ca-certificates \
        curl \
        xz-utils \
        procps \
        libglib2.0-0 \
        libgomp1 \
        libjpeg62-turbo \
        libwebp7 \
        libheif1 \
    && rm -rf /var/lib/apt/lists/*

# Install exact Node v24.18.0 linux-x64 with SHA-256 verification
RUN set -eux; \
    curl -fsSL --retry 3 "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" -o /tmp/node.tar.xz; \
    echo "${NODE_SHA256}  /tmp/node.tar.xz" | sha256sum -c -; \
    mkdir -p /opt/node; \
    tar -xJf /tmp/node.tar.xz --strip-components=1 -C /opt/node; \
    rm -f /tmp/node.tar.xz; \
    /opt/node/bin/node --version

# Install pinned @deepseek-ai/dsh@0.2.2-alpha.3 runtime from lockfile
WORKDIR /opt/review-dsh-runtime
COPY runtime/package.json runtime/package-lock.json ./
RUN set -eux; \
    npm ci --omit=dev --no-audit --no-fund --registry="${NPM_REGISTRY}"; \
    npm cache clean --force; \
    rm -rf /root/.npm

# Isolated Python venv (Pillow, pillow-heif, NumPy, OpenCV headless, RapidOCR)
COPY runtime/requirements.txt /tmp/requirements.txt
RUN python3 -m venv /opt/review-py \
    && /opt/review-py/bin/pip install --no-cache-dir \
         -i "${PIP_INDEX_URL}" \
         -r /tmp/requirements.txt \
    && (/opt/review-py/bin/pip uninstall -y opencv-python || true) \
    && /opt/review-py/bin/pip install --no-cache-dir --force-reinstall --no-deps \
         -i "${PIP_INDEX_URL}" \
         "opencv-python-headless>=4.8" \
    && rm -f /tmp/requirements.txt

# Copy Holmes v33 pure-CPU forensics engine and standalone Baker Street 221B web platform
WORKDIR /opt/holmes
COPY engine/ /opt/holmes-engine/
COPY platform/ /opt/holmes/

# Create dedicated non-root user and run strict offline build-time smoke checks
RUN set -eux; \
    groupadd -g 10001 holmes; \
    useradd -u 10001 -g 10001 -m -d /home/holmes -s /bin/bash holmes; \
    mkdir -p /workspace /data/holmes-home /data/holmes-artifacts; \
    chown -R 10001:10001 /workspace /data /home/holmes; \
    chmod 0755 /opt/holmes/entrypoint.sh /opt/holmes/holmes-proxy.mjs /opt/holmes/seed_models.mjs /opt/holmes/bin/holmes-investigate; \
    chmod -R a+rX /opt/node /opt/review-py /opt/review-dsh-runtime /opt/holmes /opt/holmes-engine; \
    chmod -R a-w /opt/holmes /opt/holmes-engine /opt/review-dsh-runtime; \
    /opt/node/bin/node --check /opt/holmes-engine/bridge.mjs; \
    /opt/node/bin/node --check /opt/holmes-engine/tools.mjs; \
    /opt/node/bin/node --check /opt/holmes/holmes-proxy.mjs; \
    /opt/node/bin/node --check /opt/holmes/seed_models.mjs; \
    /opt/node/bin/node --check /opt/holmes/brand-holmes/lib/client.js; \
    /opt/node/bin/node --check /opt/holmes/brand-holmes/lib/tool-holmes.js; \
    /opt/review-py/bin/python -m py_compile /opt/holmes-engine/forensic_tools.py /opt/holmes-engine/run_case.py /opt/holmes-engine/eval_runner.py /opt/holmes-engine/gather.py; \
    test -f /opt/holmes-engine/assets/face_detection_yunet_2023mar.onnx; \
    test -f /opt/holmes/demos/manifest.json; \
    mkdir -p /tmp/holmes-smoke && chown 10001:10001 /tmp/holmes-smoke; \
    su -s /bin/sh holmes -c '\
      HOME=/tmp/holmes-smoke DSH_HOME=/tmp/holmes-smoke/dsh REVIEW_DSH_RT=/opt/review-dsh-runtime \
      /opt/node/bin/node /opt/holmes/seed_models.mjs && \
      /opt/review-py/bin/python -B -c "import json, sys; sys.path.insert(0, \"/opt/holmes-engine\"); import forensic_tools as ft, run_case as rc; from rapidocr_onnxruntime import RapidOCR; RapidOCR(); p1=json.loads(ft.analyze_optical_physics(\"/opt/holmes/demos/case_01_df40_faceswap.jpg\")[\"text\"]); p4=json.loads(ft.analyze_optical_physics(\"/opt/holmes/demos/case_04_flux2_local_edit.jpg\")[\"text\"]); assert \"kv_dihedral_odd8\" in p4[\"metrics\"]; print(\"Holmes v33 build smoke OK:\", p1[\"regime\"], p1[\"physics_anomaly_prob\"], p4[\"regime\"], p4[\"vae_rolloff_prob\"])" \
    '; \
    rm -rf /tmp/holmes-smoke

USER 10001:10001
WORKDIR /workspace
EXPOSE 8080

HEALTHCHECK --interval=15s --timeout=3s --start-period=15s --retries=3 \
    CMD curl -fsS http://127.0.0.1:${HOLMES_PORT:-8080}/healthz || exit 1

ENTRYPOINT ["/opt/holmes/entrypoint.sh"]
