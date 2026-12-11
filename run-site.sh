#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")"

PORT="${PORT:-8000}"

echo "Serving http://localhost:${PORT}"
exec python3 -m http.server "${PORT}"
