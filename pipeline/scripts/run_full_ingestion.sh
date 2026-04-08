#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DATA_DIR="${1:-/Users/abhyudaypurohit/bdatl-project/data}"

"${PROJECT_ROOT}/pipeline/scripts/ingest_local_data.sh" "${DATA_DIR}"
"${PROJECT_ROOT}/pipeline/scripts/upload_to_hdfs.sh"
"${PROJECT_ROOT}/pipeline/scripts/run_hadoop_pipeline.sh"

echo "Full ingestion pipeline completed."
