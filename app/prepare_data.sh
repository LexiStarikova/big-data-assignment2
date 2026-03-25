#!/bin/bash

source .venv/bin/activate
export PYSPARK_DRIVER_PYTHON=$(which python)
unset PYSPARK_PYTHON

# directory-level put handles utf-8 filenames that shell glob expansion breaks
echo "uploading corpus to hdfs..."
hdfs dfs -rm -r -f /data
hdfs dfs -put data /
hdfs dfs -ls /data | tail -5

hdfs dfs -rm -r -f /input/data

echo "running prepare_data.py..."
spark-submit prepare_data.py

hdfs dfs -ls /input/data
echo "data preparation done."
