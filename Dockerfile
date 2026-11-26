# docs.vmctl.org — standalone Astro/Starlight site image (own build+deploy cadence).
# Node build stage → static dist/; only the built site lands in the nginx image.
# Bases via the harbor pull-through cache (glibc node:slim matches the committed
# package-lock.json so `npm ci` resolves the same platform binaries).
FROM harbor.zkm.de/dockerhub-cache/library/node:24.22.3-slim@sha256:873f586f3794f52281bd039bf02c048a0be08fde619338f9941bad1eb6b34530 AS build
WORKDIR /docs
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build                                   # -> /docs/dist (Astro outDir)

FROM harbor.zkm.de/dockerhub-cache/library/nginx:alpine@sha256:7fc0fb4af7bf006aeb31aea88069976060f8f0a0a86b667126742cc17f4e31ae
COPY --from=build /docs/dist /srv
COPY nginx-default.conf /etc/nginx/conf.d/default.conf
# nginx:alpine runs `nginx -g 'daemon off;'` by default.
