#!/usr/bin/env bash
set -euo pipefail

JAR_PATH="$(find jars -name 'xtable-utilities*bundled*.jar' | head -1)"
CONFIG_PATH="${1:-configs/xtable_good_layout.yaml}"

if [ -z "$JAR_PATH" ]; then
  echo "No XTable bundled jar found in jars/"
  exit 1
fi

java \
  -Daws.region=us-east-2 \
  -cp "$JAR_PATH:jars/slf4j/*:jars/aws/*" \
  org.apache.xtable.utilities.RunSync \
  --datasetConfig "$CONFIG_PATH"
