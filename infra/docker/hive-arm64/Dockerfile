FROM eclipse-temurin:17-jre-jammy

ARG HADOOP_VERSION=3.4.1
ARG HIVE_VERSION=4.0.1
ARG POSTGRES_JDBC_VERSION=42.7.5

ENV HADOOP_HOME=/opt/hadoop \
    HIVE_HOME=/opt/hive \
    HIVE_CONF_DIR=/opt/hive/conf \
    HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop \
    JAVA_HOME=/opt/java/openjdk \
    PATH=/opt/hive/bin:/opt/hadoop/bin:/opt/hadoop/sbin:$PATH

RUN apt-get update \
    && apt-get install -y --no-install-recommends bash curl ca-certificates python3 procps netcat-openbsd tini \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
      | tar -xz -C /opt \
    && mv "/opt/hadoop-${HADOOP_VERSION}" "${HADOOP_HOME}" \
    && curl -fsSL "https://archive.apache.org/dist/hive/hive-${HIVE_VERSION}/apache-hive-${HIVE_VERSION}-bin.tar.gz" \
      | tar -xz -C /opt \
    && mv "/opt/apache-hive-${HIVE_VERSION}-bin" "${HIVE_HOME}" \
    && curl -fsSL "https://jdbc.postgresql.org/download/postgresql-${POSTGRES_JDBC_VERSION}.jar" \
      -o "${HIVE_HOME}/lib/postgresql-${POSTGRES_JDBC_VERSION}.jar" \
    && mkdir -p /opt/hive/data

COPY infra/docker/hadoop-arm64/conf/core-site.xml ${HADOOP_CONF_DIR}/core-site.xml
COPY infra/docker/hadoop-arm64/conf/hdfs-site.xml ${HADOOP_CONF_DIR}/hdfs-site.xml
COPY infra/docker/hadoop-arm64/conf/mapred-site.xml ${HADOOP_CONF_DIR}/mapred-site.xml
COPY infra/docker/hive-arm64/entrypoint.sh /entrypoint.sh

RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/usr/bin/tini", "--", "/entrypoint.sh"]
