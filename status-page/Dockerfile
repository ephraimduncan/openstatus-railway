# OpenStatus status page with the self-host settings baked in.
# There is no Redis. An empty URL bypasses the cache, but a dead URL adds 600 ms to each cached read.
FROM ghcr.io/openstatushq/openstatus-status-page:a363b69
ENV HOSTNAME=:: \
    NODE_ENV=production \
    NODE_OPTIONS=--max-old-space-size=320 \
    MALLOC_ARENA_MAX=2 \
    MALLOC_MMAP_THRESHOLD_=131072 \
    SELF_HOST=true \
    FLY_REGION=self-hosted \
    AUTH_TRUST_HOST=true \
    UPSTASH_REDIS_REST_URL="" \
    UPSTASH_REDIS_REST_TOKEN=placeholder
