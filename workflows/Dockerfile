# OpenStatus workflows with the self-host settings baked in. Runs as root so
# the libSQL embedded replica can write to the Railway volume at /app/data.
FROM ghcr.io/openstatushq/openstatus-workflows:a363b69
ENV NODE_ENV=production \
    NODE_OPTIONS=--max-old-space-size=128 \
    MALLOC_ARENA_MAX=2 \
    MALLOC_MMAP_THRESHOLD_=131072 \
    SELF_HOST=true \
    FLY_REGION=self-hosted \
    UPSTASH_REDIS_REST_URL=http://localhost:6379 \
    UPSTASH_REDIS_REST_TOKEN=placeholder
USER 0:0
