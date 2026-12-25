# Pinned so the database server never changes under an existing volume on a rebuild.
# Compact the replication wallog daily or at 32 MiB so it stays small on disk and in memory.
# Checkpoint on a timer: the automatic checkpoint can stop all writes (tursodatabase/libsql#2286).
FROM ghcr.io/tursodatabase/libsql-server:d6c75af
ENV SQLD_NODE=primary \
    SQLD_MAX_CONCURRENT_CONNECTIONS=128 \
    SQLD_MAX_CONCURRENT_REQUESTS=256 \
    SQLD_MAX_LOG_SIZE=32 \
    SQLD_MAX_LOG_DURATION=86400 \
    SQLD_CHECKPOINT_INTERVAL_S=3600
