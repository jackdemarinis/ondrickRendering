FROM node:24-alpine AS dependencies
WORKDIR /app/website
COPY website/package*.json ./
RUN npm ci --no-audit --no-fund
COPY website/scripts/build.mjs ./scripts/build.mjs

# Rendered assets are cached independently from HTML, JS and server changes.
FROM dependencies AS assets
COPY website/public ./public
RUN npm run build -- --assets-only

FROM dependencies AS code
COPY website/index.html ./index.html
COPY website/src ./src
COPY assumptions_and_conflicts.md /app/assumptions_and_conflicts.md
RUN npm run build -- --code-only

FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY --from=assets --chown=node:node /app/website/dist ./dist
COPY --from=code --chown=node:node /app/website/dist ./dist
COPY --chown=node:node website/server.mjs ./server.mjs
USER node
EXPOSE 4173
CMD ["node", "server.mjs"]
