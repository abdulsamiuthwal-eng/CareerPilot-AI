FROM node:20-alpine AS builder

WORKDIR /app
COPY careerpilot-frontend/package*.json ./
RUN npm ci --only=production && npm cache clean --force

COPY careerpilot-frontend/ .
RUN npm run build

FROM nginx:1.27-alpine AS runner

RUN apk add --no-cache curl && \
    addgroup -S -g 1001 app && \
    adduser -S -u 1001 -G app app

COPY --from=builder /app/dist /usr/share/nginx/html
COPY infra/docker/nginx/nginx.conf /etc/nginx/nginx.conf
COPY infra/docker/nginx/security-headers.conf /etc/nginx/security-headers.conf

RUN chown -R app:app /usr/share/nginx/html /var/cache/nginx /var/run && \
    chmod -R 755 /usr/share/nginx/html

USER app

EXPOSE 80 443

HEALTHCHECK --interval=15s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:80/health || exit 1

CMD ["nginx", "-g", "daemon off;"]
