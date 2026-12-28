ARG GATEWAY_IMAGE=percival-plan16-phase1:local
FROM node:24.24.0-trixie-slim@sha256:fc3d17e5f2086c620cceb5410af6a7b1e44e6e3079865fbd991101784c896fe6 AS npm-deps
WORKDIR /opt/summarize
COPY package.json package-lock.json ./
RUN npm ci --omit=dev --ignore-scripts --no-audit --no-fund

FROM ${GATEWAY_IMAGE} AS pdf-deps
COPY requirements.txt /tmp/requirements.txt
RUN uv venv --python /usr/local/bin/python3.12 /opt/markitdown && \
    uv pip sync --python /opt/markitdown/bin/python --require-hashes --only-binary :all: \
        /tmp/requirements.txt && \
    uv pip check --python /opt/markitdown/bin/python

FROM ${GATEWAY_IMAGE}
COPY --from=npm-deps /usr/local/bin/node /usr/local/bin/node
COPY --from=npm-deps /usr/local/LICENSE /opt/summarize/Node-LICENSE
COPY --from=npm-deps /opt/summarize /opt/summarize
COPY --from=pdf-deps /opt/markitdown /opt/markitdown
COPY --chmod=755 markitdown-pdf /opt/summarize/markitdown-pdf
COPY --chmod=755 summarize /usr/local/bin/summarize
