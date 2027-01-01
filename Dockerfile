# syntax=docker/dockerfile:1.7

# Motor dos vídeos: o Node e a biblioteca de desenho (já compilada para amd64 e arm64)
FROM node:22-bookworm-slim AS motor
WORKDIR /motor
COPY app/estudio/package.json app/estudio/package-lock.json ./
RUN npm ci --omit=dev --no-audit --no-fund

FROM python:3.12-slim-bookworm

ARG APP_VERSION=dev
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    APP_VERSION=${APP_VERSION} \
    DATA_DIR=/data \
    TZ=America/Sao_Paulo

RUN apt-get update \
 && apt-get install -y --no-install-recommends ffmpeg libatomic1 ca-certificates tzdata curl \
 && rm -rf /var/lib/apt/lists/*

COPY --from=motor /usr/local/bin/node /usr/local/bin/node

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY app ./app
COPY --from=motor /motor/node_modules ./app/estudio/node_modules
COPY VERSION ./VERSION
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh

# /data vai vazia: com subpastas, painel e worker disputam a primeira cópia para o volume novo e um deles falha
RUN chmod +x /usr/local/bin/docker-entrypoint.sh \
 && useradd -u 1000 -m -s /bin/bash postop \
 && mkdir /data \
 && chown postop:postop /data

USER postop
VOLUME ["/data"]
EXPOSE 8000

# O worker desativa este healthcheck na stack (não tem servidor HTTP)
HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 \
  CMD curl -fsS http://127.0.0.1:8000/api/health || exit 1

ENTRYPOINT ["docker-entrypoint.sh"]
CMD ["api"]
