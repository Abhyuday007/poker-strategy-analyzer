FROM eclipse-temurin:17-jre-jammy

ARG HADOOP_VERSION=3.4.1
ARG PIG_VERSION=0.17.0

ENV HADOOP_HOME=/opt/hadoop \
    PIG_HOME=/opt/pig \
    HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop \
    JAVA_HOME=/opt/java/openjdk \
    PATH=/opt/hadoop/bin:/opt/hadoop/sbin:/opt/pig/bin:$PATH

RUN apt-get update \
    && apt-get install -y --no-install-recommends bash curl ca-certificates python3 procps netcat-openbsd tini \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL "https://archive.apache.org/dist/hadoop/common/hadoop-${HADOOP_VERSION}/hadoop-${HADOOP_VERSION}.tar.gz" \
      | tar -xz -C /opt \
    && mv "/opt/hadoop-${HADOOP_VERSION}" "${HADOOP_HOME}" \
    && curl -fsSL "https://archive.apache.org/dist/pig/pig-${PIG_VERSION}/pig-${PIG_VERSION}.tar.gz" \
      | tar -xz -C /opt \
    && mv "/opt/pig-${PIG_VERSION}" "${PIG_HOME}" \
    && mkdir -p /var/lib/hadoop/hdfs/name /var/lib/hadoop/hdfs/data /var/lib/hadoop/tmp /var/lib/hadoop/yarn /var/lib/hadoop/mapred

COPY infra/docker/hadoop-arm64/conf/core-site.xml ${HADOOP_CONF_DIR}/core-site.xml
COPY infra/docker/hadoop-arm64/conf/hdfs-site.xml ${HADOOP_CONF_DIR}/hdfs-site.xml
COPY infra/docker/hadoop-arm64/conf/yarn-site.xml ${HADOOP_CONF_DIR}/yarn-site.xml
COPY infra/docker/hadoop-arm64/conf/mapred-site.xml ${HADOOP_CONF_DIR}/mapred-site.xml
COPY infra/docker/hadoop-arm64/entrypoint.sh /entrypoint.sh

RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/usr/bin/tini", "--", "/entrypoint.sh"]
