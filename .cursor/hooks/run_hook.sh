#!/usr/bin/env bash
# Wrapper: project hooks run from repo root (see Cursor hooks.json paths).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
exec python3 .cursor/hooks/bd_assistant_hook.py "${1:-auto}"
