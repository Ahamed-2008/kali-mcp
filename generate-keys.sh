#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
KEY_DIR="$SCRIPT_DIR/keys"

mkdir -p "$KEY_DIR"

if [ -f "$KEY_DIR/id_ed25519" ]; then
    echo "Key pair already exists at $KEY_DIR/id_ed25519"
    exit 0
fi

ssh-keygen -t ed25519 -N '' -C 'kali-mcp' -f "$KEY_DIR/id_ed25519"
chmod 600 "$KEY_DIR/id_ed25519"
chmod 644 "$KEY_DIR/id_ed25519.pub"

echo "Created:"
echo "  $KEY_DIR/id_ed25519      (private - mounted into the MCP container)"
echo "  $KEY_DIR/id_ed25519.pub  (public  - mounted into the Kali container)"
