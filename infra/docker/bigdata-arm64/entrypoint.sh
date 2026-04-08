#!/usr/bin/env bash
set -euo pipefail

export HADOOP_HOME="${HADOOP_HOME:-/usr/local/hadoop}"
export HIVE_HOME="${HIVE_HOME:-/usr/local/apache-hive-2.3.5-bin}"
export PATH="${HADOOP_HOME}/bin:${HADOOP_HOME}/sbin:${HIVE_HOME}/bin:${PATH}"

RUNTIME_DIR="/opt/bigdata-runtime"
HDFS_DIR="${RUNTIME_DIR}/hdfs"
HIVE_DIR="${RUNTIME_DIR}/hive"
LOG_DIR="${RUNTIME_DIR}/logs"
NAME_DIR="${HDFS_DIR}/name"
DATA_DIR="${HDFS_DIR}/data"
WAREHOUSE_DIR="${HIVE_DIR}/warehouse"
METASTORE_DIR="${HIVE_DIR}/metastore"
DERBY_DIR="${HIVE_DIR}/derby"
NAME_VERSION_FILE="${NAME_DIR}/current/VERSION"
DATA_VERSION_FILE="${DATA_DIR}/current/VERSION"

mkdir -p "${LOG_DIR}" "${NAME_DIR}" "${DATA_DIR}" "${WAREHOUSE_DIR}" "${METASTORE_DIR}" "${DERBY_DIR}"

cat >"${HADOOP_HOME}/etc/hadoop/core-site.xml" <<EOF
<configuration>
  <property>
    <name>fs.defaultFS</name>
    <value>hdfs://localhost:9000</value>
  </property>
</configuration>
EOF

cat >"${HADOOP_HOME}/etc/hadoop/hdfs-site.xml" <<EOF
<configuration>
  <property>
    <name>dfs.replication</name>
    <value>1</value>
  </property>
  <property>
    <name>dfs.namenode.name.dir</name>
    <value>file://${NAME_DIR}</value>
  </property>
  <property>
    <name>dfs.datanode.data.dir</name>
    <value>file://${DATA_DIR}</value>
  </property>
  <property>
    <name>dfs.namenode.rpc-bind-host</name>
    <value>0.0.0.0</value>
  </property>
  <property>
    <name>dfs.namenode.servicerpc-bind-host</name>
    <value>0.0.0.0</value>
  </property>
</configuration>
EOF

cat >"${HIVE_HOME}/conf/hive-site.xml" <<EOF
<configuration>
  <property>
    <name>hive.metastore.warehouse.dir</name>
    <value>${WAREHOUSE_DIR}</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionURL</name>
    <value>jdbc:derby:;databaseName=${DERBY_DIR}/metastore_db;create=true</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionDriverName</name>
    <value>org.apache.derby.jdbc.EmbeddedDriver</value>
  </property>
  <property>
    <name>hive.metastore.uris</name>
    <value>thrift://localhost:9083</value>
  </property>
  <property>
    <name>hive.metastore.port</name>
    <value>9083</value>
  </property>
  <property>
    <name>hive.server2.thrift.bind.host</name>
    <value>0.0.0.0</value>
  </property>
  <property>
    <name>hive.server2.thrift.port</name>
    <value>10000</value>
  </property>
  <property>
    <name>hive.server2.transport.mode</name>
    <value>binary</value>
  </property>
  <property>
    <name>hive.server2.enable.doAs</name>
    <value>false</value>
  </property>
</configuration>
EOF

if [[ -f "${NAME_VERSION_FILE}" && -f "${DATA_VERSION_FILE}" ]]; then
  nn_cluster_id="$(grep '^clusterID=' "${NAME_VERSION_FILE}" | cut -d= -f2- || true)"
  dn_cluster_id="$(grep '^clusterID=' "${DATA_VERSION_FILE}" | cut -d= -f2- || true)"
  if [[ -n "${nn_cluster_id}" && -n "${dn_cluster_id}" && "${nn_cluster_id}" != "${dn_cluster_id}" ]]; then
    rm -rf "${NAME_DIR}/current" "${DATA_DIR}/current"
  fi
fi

if ! hdfs dfsadmin -report >/dev/null 2>&1; then
  rm -rf "${NAME_DIR}/current" "${DATA_DIR}/current"
  hdfs namenode -format -force -nonInteractive >"${LOG_DIR}/hdfs-format.log" 2>&1 || true
fi

hadoop-daemon.sh stop namenode >/dev/null 2>&1 || true
hadoop-daemon.sh stop datanode >/dev/null 2>&1 || true
hadoop-daemon.sh stop secondarynamenode >/dev/null 2>&1 || true
yarn-daemon.sh stop resourcemanager >/dev/null 2>&1 || true
yarn-daemon.sh stop nodemanager >/dev/null 2>&1 || true
pkill -f HiveServer2 >/dev/null 2>&1 || true
pkill -f 'hive --service metastore' >/dev/null 2>&1 || true

hadoop-daemon.sh start namenode || true
hadoop-daemon.sh start datanode || true
hadoop-daemon.sh start secondarynamenode || true
yarn-daemon.sh start resourcemanager || true
yarn-daemon.sh start nodemanager || true

for _ in $(seq 1 30); do
  if hdfs dfsadmin -report 2>/dev/null | grep -q "Live datanodes (1)"; then
    break
  fi
  sleep 2
done

schematool -dbType derby -initSchema >"${LOG_DIR}/hive-schema.log" 2>&1 || true

hive --service metastore -p 9083 >"${LOG_DIR}/hive-metastore.log" 2>&1 &
while ! nc -z localhost 9083; do
  sleep 2
done

sleep 8
hiveserver2 >"${LOG_DIR}/hiveserver2.log" 2>&1 &

while ! nc -z localhost 9000; do
  sleep 2
done

while ! nc -z localhost 10000; do
  sleep 2
done

tail -f "${LOG_DIR}/hive-metastore.log" "${LOG_DIR}/hiveserver2.log"
