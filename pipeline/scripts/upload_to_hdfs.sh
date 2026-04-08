#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
COMPOSE_FILE="${PROJECT_ROOT}/infra/docker-compose.yml"
STORAGE_ROOT="${PROJECT_ROOT}/storage"

docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -mkdir -p /data/raw/poker/kaggle
docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -mkdir -p /data/raw/reference/poker-hand
docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -mkdir -p /data/raw/irc
docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -mkdir -p /data/staging
docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -mkdir -p /warehouse/curated/hand_events

docker compose -f "${COMPOSE_FILE}" exec -T bigdata sh -lc "hdfs dfs -put -f /opt/poker-storage/landing/raw/kaggle/*.txt /data/raw/poker/kaggle/"
docker compose -f "${COMPOSE_FILE}" exec -T bigdata sh -lc "if ls /opt/poker-storage/landing/reference/poker-hand/* >/dev/null 2>&1; then hdfs dfs -put -f /opt/poker-storage/landing/reference/poker-hand/* /data/raw/reference/poker-hand/; fi"
docker compose -f "${COMPOSE_FILE}" exec -T bigdata sh -lc "if [ -d /opt/poker-storage/landing/raw/irc ]; then hdfs dfs -put -f /opt/poker-storage/landing/raw/irc/* /data/raw/irc/ || true; fi"

echo "Landing data uploaded to HDFS."
