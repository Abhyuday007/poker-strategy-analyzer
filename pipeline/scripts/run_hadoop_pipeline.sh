#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
COMPOSE_FILE="${PROJECT_ROOT}/infra/docker-compose.yml"

docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -rm -r -f /data/staging/hand_events_raw || true
docker compose -f "${COMPOSE_FILE}" exec -T bigdata hdfs dfs -rm -r -f /warehouse/curated/hand_events || true

docker compose -f "${COMPOSE_FILE}" exec -T bigdata bash -lc '
export HADOOP_HOME="${HADOOP_HOME:-/usr/local/hadoop}"
STREAMING_JAR=$(find "${HADOOP_HOME}/share/hadoop/tools/lib" -name "hadoop-streaming-*.jar" | head -n 1)
hadoop jar "${STREAMING_JAR}" \
  -D mapreduce.job.name=poker-hand-events \
  -D mapreduce.job.reduces=0 \
  -files /opt/project/pipeline/mapreduce/hand_history_mapper.py \
  -mapper "python3 hand_history_mapper.py" \
  -input /data/raw/poker/kaggle \
  -output /data/staging/hand_events_raw
'

docker compose -f "${COMPOSE_FILE}" exec -T bigdata pig -x mapreduce \
  -param INPUT=/data/staging/hand_events_raw \
  -param OUTPUT=/warehouse/curated/hand_events \
  -f /opt/project/pipeline/pig/clean_hand_events.pig

docker compose -f "${COMPOSE_FILE}" exec -T bigdata beeline \
  -u jdbc:hive2://localhost:10000/default \
  -n root \
  -f /opt/project/pipeline/hive/schema.hql

echo "MapReduce, Pig, and Hive refresh completed."
