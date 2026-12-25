FROM alpine:3.21
RUN apk add --no-cache curl jq
COPY os-admin db-write-check /usr/local/bin/
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /usr/local/bin/os-admin /usr/local/bin/db-write-check /entrypoint.sh
ENTRYPOINT ["/entrypoint.sh"]
