# OpenStatus status page with the self-host settings baked in.
# There is no Redis. An empty URL bypasses the cache, but a dead URL adds 600 ms to each cached read.
FROM ghcr.io/openstatushq/openstatus-status-page:a363b69
# Link previews load an image from hosted OpenStatus, which shows a status from a different database.
# Remove these image tags from the bundle. If their text is missing or remains, the build stops.
# Delete this block when the pinned image contains openstatusHQ/openstatus#3346.
USER 0:0
RUN f=$(grep -rlF '/api/og/page?slug=' .next/server) \
    && sed -i 's#images:\[`/api/og/page[^]`]*`\],##g' $f \
    && ! grep -rqF '/api/og/page' .next/server
USER 1000:1000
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
