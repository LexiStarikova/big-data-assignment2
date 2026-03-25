#!/bin/bash
# runs on master node only

$HADOOP_HOME/sbin/start-dfs.sh
$HADOOP_HOME/sbin/start-yarn.sh
mapred --daemon start historyserver

jps -lm
hdfs dfsadmin -report
hdfs dfsadmin -safemode leave

hdfs dfs -mkdir -p /apps/spark/jars
hdfs dfs -chmod 744 /apps/spark/jars
hdfs dfs -put /usr/local/spark/jars/* /apps/spark/jars/
hdfs dfs -chmod +rx /apps/spark/jars/

# create hdfs dir for spark event logs and enable history server
hdfs dfs -mkdir -p /spark-logs
hdfs dfs -chmod 777 /spark-logs

cat >> /usr/local/spark/conf/spark-defaults.conf <<'EOF'
spark.eventLog.enabled=true
spark.eventLog.dir=hdfs:///spark-logs
spark.history.fs.logDirectory=hdfs:///spark-logs
EOF

$SPARK_HOME/sbin/start-history-server.sh

scala -version
jps -lm

hdfs dfs -mkdir -p /user/root
