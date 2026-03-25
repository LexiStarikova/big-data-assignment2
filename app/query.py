import sys
import math
import re
from pyspark.sql import SparkSession
from cassandra.cluster import Cluster


def main():
    query = sys.argv[1] if len(sys.argv) > 1 else ""
    query_terms = re.findall(r'[a-zA-Z0-9]+', query.lower())

    if not query_terms:
        print("empty query.")
        return

    cluster = Cluster(['cassandra-server'])
    session = cluster.connect('search_engine')

    stat_row = session.execute("SELECT total_docs, total_length FROM global_stats WHERE id=1").one()
    if not stat_row:
        print("no index found in cassandra.")
        return

    N = stat_row.total_docs
    dlavg = stat_row.total_length / N if N > 0 else 1.0

    # pull only the rows relevant to the query terms
    dfs = {}
    idx_rows = []
    for t in query_terms:
        row = session.execute("SELECT df FROM terms WHERE term=%s", (t,)).one()
        if row:
            dfs[t] = row.df
            for r in session.execute("SELECT doc_id, tf FROM inverted_index WHERE term=%s", (t,)):
                idx_rows.append((r.doc_id, (t, r.tf)))

    if not idx_rows:
        print("no relevant documents found.")
        return

    unique_docs = list(set(r[0] for r in idx_rows))
    doc_rows = []
    for d_id in unique_docs:
        r = session.execute("SELECT title, length FROM docs WHERE doc_id=%s", (d_id,)).one()
        if r:
            doc_rows.append((d_id, (r.title, r.length)))

    spark = SparkSession.builder.appName("BM25 Search").getOrCreate()
    sc = spark.sparkContext
    sc.setLogLevel("ERROR")

    k1 = 1.5
    b  = 0.75

    rdd_idx_grouped = sc.parallelize(idx_rows).groupByKey()
    rdd_joined = rdd_idx_grouped.join(sc.parallelize(doc_rows))

    def compute_bm25(record):
        doc_id = record[0]
        term_tfs = record[1][0]
        title, dl = record[1][1]
        score = 0.0
        for t, tf in term_tfs:
            idf = math.log(N / dfs[t])
            score += idf * (tf * (k1 + 1)) / (tf + k1 * (1 - b + b * (dl / dlavg)))
        return (doc_id, title, score)

    top10 = sc.parallelize(idx_rows) \
              .groupByKey() \
              .join(sc.parallelize(doc_rows)) \
              .map(compute_bm25) \
              .sortBy(lambda x: x[2], ascending=False) \
              .take(10)

    print(f"\n{'='*46}")
    print(f"top 10 results for: '{query}'")
    print(f"{'='*46}\n")
    for i, (d_id, title, score) in enumerate(top10):
        print(f"{i+1:2}. [{d_id}] {title}  ({score:.4f})")
    print(f"\n{'='*46}\n")


if __name__ == "__main__":
    main()
