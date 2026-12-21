#!/usr/bin/env bash
set -euo pipefail

# Gemini CLI (or any stdio MCP client) should launch this script.
# -T disables TTY allocation so stdout carries only MCP JSON-RPC messages.
SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

exec docker compose run --rm -T mcp
