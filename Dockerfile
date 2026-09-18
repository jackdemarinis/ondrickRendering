FROM node:24-alpine AS build
WORKDIR /app/website
COPY website/package*.json ./
RUN npm ci
COPY website/index.html ./index.html
COPY website/src ./src
COPY website/public ./public
COPY website/scripts/build.mjs ./scripts/build.mjs
COPY website/server.mjs ./server.mjs
COPY assumptions_and_conflicts.md /app/assumptions_and_conflicts.md
RUN npm run build
FROM node:24-alpine
WORKDIR /app
ENV NODE_ENV=production
COPY --from=build --chown=node:node /app/website/dist ./dist
COPY --from=build --chown=node:node /app/website/server.mjs ./server.mjs
USER node
EXPOSE 4173
CMD ["node", "server.mjs"]
