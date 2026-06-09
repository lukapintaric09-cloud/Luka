#!/usr/bin/env bash
set -euo pipefail

PORT="${1:-8080}"
URL="http://localhost:${PORT}/web/"

echo "Pokrećem Mini ERP aplikaciju na ${URL}"

if command -v xdg-open >/dev/null 2>&1; then
  (sleep 1; xdg-open "${URL}" >/dev/null 2>&1 || true) &
elif command -v open >/dev/null 2>&1; then
  (sleep 1; open "${URL}" >/dev/null 2>&1 || true) &
elif command -v start >/dev/null 2>&1; then
  (sleep 1; start "${URL}" >/dev/null 2>&1 || true) &
else
  echo "Nisam našao auto-open komandu. Otvori ručno: ${URL}"
fi

python3 server.py "${PORT}"
