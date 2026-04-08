# Infra Notes

This folder contains the ARM64-first local big-data stack for the project.

## Apple Silicon guidance

- Avoid old `bde2020` Hadoop images for M2 development. Docker Hub tag pages show common tags such as `bde2020/hadoop-base` and `bde2020/hadoop-datanode` published as `linux/amd64`, which means Docker Desktop will run them via emulation on Apple Silicon.
- Prefer images or base layers that explicitly support `linux/arm64`, or build your own Hadoop image from a multi-arch Java base and Apache tarballs.
- This repo takes the custom-build route for Hadoop and Hive. The images are built from `eclipse-temurin` plus Apache binary tarballs so the stack stays native on ARM64.

## Services

- `namenode`
- `datanode`
- `resourcemanager`
- `nodemanager`
- `historyserver`
- `postgres`
- `hive-metastore`
- `hiveserver2`
- `fastapi`

## Example startup

```bash
cd infra
cp .env.example .env
docker compose up --build -d
```

## Ingestion flow

From the project root:

```bash
bash pipeline/scripts/run_full_ingestion.sh /Users/abhyudaypurohit/bdatl-project/data
```

That orchestrates:

1. Local archive extraction into `storage/landing`
2. HDFS upload into `/data/raw/...`
3. Hadoop Streaming parsing into `/data/staging/hand_events_raw`
4. Pig cleanup into `/warehouse/curated/hand_events`
5. Hive view refresh from `pipeline/hive/schema.hql`

## Source links used for the ARM64 recommendation

- [bde2020/hadoop-base tags](https://hub.docker.com/r/bde2020/hadoop-base/tags)
- [bde2020/hadoop-datanode tags](https://hub.docker.com/r/bde2020/hadoop-datanode/tags)
- [eclipse-temurin overview](https://hub.docker.com/_/eclipse-temurin)
- [Apache Hadoop binary downloads](https://hadoop.apache.org/releases.html)

Inference:

Because the commonly copied `bde2020` Hadoop images expose `linux/amd64` tags and are several years old, they are poor defaults for an M2-local setup. Building Hadoop and Hive from Apache distributions on a multi-arch Java base is the safest way to keep the cluster native on Apple Silicon.
