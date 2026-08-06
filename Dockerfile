# docs.vmctl.org — standalone Astro/Starlight site image (own build+deploy cadence).
# Node build stage → static dist/; only the built site lands in the nginx image.
# Bases via the harbor pull-through cache (glibc node:slim matches the committed
# package-lock.json so `npm ci` resolves the same platform binaries).
FROM harbor.zkm.de/dockerhub-cache/library/node:24-slim AS build
WORKDIR /docs
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build                                   # -> /docs/dist (Astro outDir)

FROM harbor.zkm.de/dockerhub-cache/library/nginx:alpine
COPY --from=build /docs/dist /srv
COPY nginx-default.conf /etc/nginx/conf.d/default.conf
# nginx:alpine runs `nginx -g 'daemon off;'` by default.
