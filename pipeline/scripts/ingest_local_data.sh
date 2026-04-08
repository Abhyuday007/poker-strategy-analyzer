#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DATA_DIR="${1:-/Users/abhyudaypurohit/bdatl-project/data}"
STORAGE_ROOT="${PROJECT_ROOT}/storage"
IRC_MONTHS="${IRC_MONTHS:-199802}"

mkdir -p "${STORAGE_ROOT}"

python3 "${PROJECT_ROOT}/pipeline/scripts/extract_datasets.py" \
  --data-dir "${DATA_DIR}" \
  --output-root "${STORAGE_ROOT}" \
  --datasets kaggle poker-hand irc \
  --irc-holdem-months ${IRC_MONTHS}

echo "Local datasets extracted into ${STORAGE_ROOT}/landing"
