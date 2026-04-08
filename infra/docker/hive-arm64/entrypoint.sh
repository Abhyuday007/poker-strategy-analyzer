#!/usr/bin/env bash
set -euo pipefail

role="${HIVE_ROLE:-hiveserver2}"
db="${HIVE_METASTORE_DB:-metastore}"
user="${HIVE_METASTORE_USER:-hive}"
password="${HIVE_METASTORE_PASSWORD:-hive}"

cat > "${HIVE_CONF_DIR}/hive-site.xml" <<EOF
<?xml version="1.0"?>
<configuration>
  <property>
    <name>javax.jdo.option.ConnectionURL</name>
    <value>jdbc:postgresql://postgres:5432/${db}</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionDriverName</name>
    <value>org.postgresql.Driver</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionUserName</name>
    <value>${user}</value>
  </property>
  <property>
    <name>javax.jdo.option.ConnectionPassword</name>
    <value>${password}</value>
  </property>
  <property>
    <name>hive.metastore.uris</name>
    <value>thrift://hive-metastore:9083</value>
  </property>
  <property>
    <name>hive.metastore.warehouse.dir</name>
    <value>/warehouse</value>
  </property>
  <property>
    <name>hive.server2.thrift.bind.host</name>
    <value>0.0.0.0</value>
  </property>
  <property>
    <name>hive.server2.enable.doAs</name>
    <value>false</value>
  </property>
  <property>
    <name>hive.metastore.schema.verification</name>
    <value>false</value>
  </property>
  <property>
    <name>fs.defaultFS</name>
    <value>hdfs://namenode:9000</value>
  </property>
</configuration>
EOF

wait_for() {
  local host="$1"
  local port="$2"
  until nc -z "${host}" "${port}"; do
    echo "Waiting for ${host}:${port}..."
    sleep 3
  done
}

wait_for postgres 5432
wait_for namenode 9000

if [ "${role}" = "metastore" ]; then
  schematool -dbType postgres -info >/dev/null 2>&1 || schematool -dbType postgres -initSchema
  exec hive --service metastore
fi

wait_for hive-metastore 9083
exec hiveserver2
