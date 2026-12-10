# OpenStatus ingest server (receives results from probes).
# The server logs every request to stderr, and Railway shows all stderr lines
# as errors. Thus, stderr goes to stdout.
FROM ghcr.io/openstatushq/openstatus-private-location:a363b69
ENV GIN_MODE=release \
    GOMEMLIMIT=64MiB
CMD ["sh", "-c", "exec /opt/bin/private-location 2>&1"]
