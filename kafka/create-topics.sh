#!/bin/sh
set -eu
for suffix in electronics clothing grocery completed failed; do
  /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:9092 --create --if-not-exists \
    --topic "orders.$suffix" --partitions 3 --replication-factor 1 --config retention.ms=86400000
done
