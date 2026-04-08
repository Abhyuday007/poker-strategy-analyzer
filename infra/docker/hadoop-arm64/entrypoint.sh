#!/usr/bin/env bash
set -euo pipefail

role="${HADOOP_ROLE:-namenode}"

wait_for_namenode() {
  until nc -z namenode 9000; do
    echo "Waiting for namenode:9000..."
    sleep 3
  done
}

case "${role}" in
  namenode)
    if [ ! -f /var/lib/hadoop/hdfs/name/current/VERSION ]; then
      hdfs namenode -format -nonInteractive -clusterId poker-cluster
    fi
    exec hdfs namenode
    ;;
  datanode)
    wait_for_namenode
    exec hdfs datanode
    ;;
  resourcemanager)
    wait_for_namenode
    exec yarn resourcemanager
    ;;
  nodemanager)
    wait_for_namenode
    exec yarn nodemanager
    ;;
  historyserver)
    wait_for_namenode
    mapred --daemon start historyserver
    tail -f "${HADOOP_HOME}/logs/"*
    ;;
  *)
    exec "$@"
    ;;
esac
