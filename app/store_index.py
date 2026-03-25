from pyspark.sql import SparkSession
from cassandra.cluster import Cluster


def init_cassandra():
    cluster = Cluster(['cassandra-server'])
    session = cluster.connect()

    session.execute("""
        CREATE KEYSPACE IF NOT EXISTS search_engine
        WITH replication = {'class': 'SimpleStrategy', 'replication_factor': '1'}
    """)
    session.set_keyspace('search_engine')

    session.execute("""
        CREATE TABLE IF NOT EXISTS docs (
            doc_id text PRIMARY KEY,
            title text,
            length int
        )
    """)

    session.execute("""
        CREATE TABLE IF NOT EXISTS terms (
            term text PRIMARY KEY,
            df int
        )
    """)

    # partition key is term so lookups by term are fast
    session.execute("""
        CREATE TABLE IF NOT EXISTS inverted_index (
            term text,
            doc_id text,
            tf int,
            PRIMARY KEY (term, doc_id)
        )
    """)

    session.execute("""
        CREATE TABLE IF NOT EXISTS global_stats (
            id int PRIMARY KEY,
            total_docs int,
            total_length int
        )
    """)
    print("cassandra tables ready.")


def process_partition(iterator):
    from cassandra.cluster import Cluster
    cluster = Cluster(['cassandra-server'])
    session = cluster.connect('search_engine')

    insert_doc  = session.prepare("INSERT INTO docs (doc_id, title, length) VALUES (?, ?, ?)")
    insert_stat = session.prepare("INSERT INTO global_stats (id, total_docs, total_length) VALUES (1, ?, ?)")
    insert_term = session.prepare("INSERT INTO terms (term, df) VALUES (?, ?)")
    insert_idx  = session.prepare("INSERT INTO inverted_index (term, doc_id, tf) VALUES (?, ?, ?)")

    for line in iterator:
        parts = line.strip().split('\t')
        if not parts:
            continue
        rtype = parts[0]
        try:
            if rtype == 'DOC' and len(parts) == 4:
                session.execute(insert_doc, (parts[1], parts[2], int(parts[3])))
            elif rtype == 'STAT' and len(parts) == 3:
                session.execute(insert_stat, (int(parts[1]), int(parts[2])))
            elif rtype == 'TERM' and len(parts) == 3:
                session.execute(insert_term, (parts[1], int(parts[2])))
            elif rtype == 'INDEX' and len(parts) == 4:
                session.execute(insert_idx, (parts[1], parts[2], int(parts[3])))
        except Exception as e:
            print(f"error inserting line: {line.strip()} -> {e}")


if __name__ == "__main__":
    init_cassandra()

    spark = SparkSession.builder \
        .appName("Store Index") \
        .getOrCreate()

    rdd = spark.sparkContext.textFile("/indexer/index/*")
    rdd.foreachPartition(process_partition)

    print("index stored in cassandra.")
