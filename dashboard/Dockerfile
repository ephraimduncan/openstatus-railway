# OpenStatus dashboard with the self-host settings baked in, so the Railway
# template only carries secrets and cross-service references.
FROM ghcr.io/openstatushq/openstatus-dashboard:a363b69
ENV HOSTNAME=:: \
    NODE_ENV=production \
    NODE_OPTIONS=--max-old-space-size=320 \
    MALLOC_ARENA_MAX=2 \
    MALLOC_MMAP_THRESHOLD_=131072 \
    NODE_COMPILE_CACHE=/home/node/compile-cache \
    SELF_HOST=true \
    FLY_REGION=self-hosted \
    AUTH_TRUST_HOST=true \
    UPSTASH_REDIS_REST_URL=http://localhost:6379 \
    UPSTASH_REDIS_REST_TOKEN=placeholder
