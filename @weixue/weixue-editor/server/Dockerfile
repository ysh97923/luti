# syntax=docker/dockerfile:1.7

ARG NODE_IMAGE=node:24-bookworm-slim
ARG PNPM_VERSION=10.34.0

FROM ${NODE_IMAGE} AS build
ARG PNPM_VERSION
WORKDIR /app

RUN corepack enable && corepack prepare "pnpm@${PNPM_VERSION}" --activate
COPY package.json pnpm-lock.yaml tsconfig.json tsconfig.build.json ./
RUN pnpm install --frozen-lockfile

COPY src ./src
COPY scripts ./scripts
RUN pnpm run typecheck \
  && pnpm run build \
  && pnpm run verify:production

FROM ${NODE_IMAGE} AS production-dependencies
ARG PNPM_VERSION
WORKDIR /app

RUN corepack enable && corepack prepare "pnpm@${PNPM_VERSION}" --activate
COPY package.json pnpm-lock.yaml ./
RUN pnpm install --prod --frozen-lockfile \
  && test ! -e node_modules/node-knife4j-ui \
  && ! find node_modules/.pnpm -maxdepth 1 -name 'node-knife4j-ui*' | grep -q . \
  && node -e "const f=require('node:fs');const p=require('./package.json');delete p.devDependencies;p.scripts={start:p.scripts.start};f.writeFileSync('package.json',JSON.stringify(p,null,2)+'\n')"

FROM ${NODE_IMAGE} AS runtime
ARG APP_VERSION=1.0.0
ENV NODE_ENV=production \
    HOST=0.0.0.0 \
    PORT=7003
LABEL org.opencontainers.image.title="Weixue Editor Server" \
      org.opencontainers.image.version="${APP_VERSION}"

WORKDIR /app
COPY --from=production-dependencies --chown=node:node /app/package.json ./package.json
COPY --from=production-dependencies --chown=node:node /app/node_modules ./node_modules
COPY --from=build --chown=node:node /app/dist ./dist
COPY --from=build --chown=node:node /app/scripts/run-with-env.mjs ./scripts/run-with-env.mjs

RUN mkdir -p /app/.cache/formula-svg && chown -R node:node /app/.cache

USER node
EXPOSE 7003
HEALTHCHECK --interval=30s --timeout=3s --start-period=15s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:7003/api/editor/health').then(r=>{if(!r.ok)process.exit(1)}).catch(()=>process.exit(1))"

CMD ["node", "--enable-source-maps", "dist/index.js"]
