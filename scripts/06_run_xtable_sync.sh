#!/usr/bin/env bash
set -euo pipefail

JAR_PATH="$(find jars -name 'xtable-utilities*bundled*.jar' | head -1)"
CONFIG_PATH="${1:-configs/xtable_good_layout.yaml}"
AWS_REGION="${AWS_REGION:-us-west-2}"

if [ -z "$JAR_PATH" ]; then
  echo "No XTable bundled jar found in jars/"
  exit 1
fi

java \
  -Daws.region="$AWS_REGION" \
  -cp "$JAR_PATH:jars/slf4j/*:jars/aws/*" \
  org.apache.xtable.utilities.RunSync \
  --datasetConfig "$CONFIG_PATH"
