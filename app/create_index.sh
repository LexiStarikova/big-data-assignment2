#!/bin/bash

INPUT_PATH=${1:-/input/data}
echo "indexing documents from $INPUT_PATH"

hdfs dfs -rm -r -f /indexer/index

STREAMING_JAR=$(find $HADOOP_HOME/share/hadoop/tools/lib/ -name "hadoop-streaming-*.jar" | head -n 1)

yarn jar $STREAMING_JAR \
  -D mapreduce.job.reduces=1 \
  -input  $INPUT_PATH \
  -output /indexer/index \
  -mapper  "python3 mapper1.py" \
  -reducer "python3 reducer1.py" \
  -file /app/mapreduce/mapper1.py \
  -file /app/mapreduce/reducer1.py

echo "index written to /indexer/index"
hdfs dfs -ls /indexer/index
