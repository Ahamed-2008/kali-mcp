#!/bin/sh
set -eu

# The MCP container's public key is mounted here by docker-compose.
KEY_SRC=""
for candidate in /run/secrets/kali_authorized_keys /keys/id_ed25519.pub; do
    if [ -f "$candidate" ]; then
        KEY_SRC="$candidate"
        break
    fi
done

if [ -z "$KEY_SRC" ]; then
    echo "[kali-entrypoint] No public key found. Run ./generate-keys.sh first." >&2
    exit 1
fi

mkdir -p /root/.ssh
cat "$KEY_SRC" > /root/.ssh/authorized_keys
chmod 700 /root/.ssh
chmod 600 /root/.ssh/authorized_keys
mkdir -p /run/sshd

# Allow an explicit command (e.g. /bin/bash) for debugging; otherwise run sshd.
if [ "$#" -gt 0 ]; then
    exec "$@"
fi

exec /usr/sbin/sshd -D -e
