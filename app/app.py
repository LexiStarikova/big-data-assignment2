from cassandra.cluster import Cluster

cluster = Cluster(['cassandra-server'])
session = cluster.connect()

rows = session.execute("SELECT keyspace_name FROM system_schema.keyspaces")
for row in rows:
    print(row.keyspace_name)

session.shutdown()
cluster.shutdown()
