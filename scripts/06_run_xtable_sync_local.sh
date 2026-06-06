#!/usr/bin/env bash
set -euo pipefail

JAR_PATH="$(find jars -name 'xtable-utilities*bundled*.jar' | head -1)"
CONFIG_PATH="configs/xtable_local_good_layout.yaml"

if [ -z "$JAR_PATH" ]; then
  echo "No XTable bundled jar found in jars/"
  exit 1
fi

java -cp "$JAR_PATH:jars/slf4j/*" \
  org.apache.xtable.utilities.RunSync \
  --datasetConfig "$CONFIG_PATH"
