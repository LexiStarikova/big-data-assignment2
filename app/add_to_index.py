import sys
import os
import re
from cassandra.cluster import Cluster

if len(sys.argv) < 2:
    print("usage: python add_to_index.py <path/to/docid_title.txt>")
    sys.exit(1)

filepath = sys.argv[1]
if not os.path.exists(filepath):
    print(f"file not found: {filepath}")
    sys.exit(1)

with open(filepath, 'r', encoding='utf-8') as f:
    text = f.read()

basename = os.path.basename(filepath).replace('.txt', '')
parts = basename.split('_', 1)
doc_id    = parts[0]
doc_title = parts[1] if len(parts) > 1 else ""

words = re.findall(r'[a-zA-Z0-9]+', text.lower())
doc_length = len(words)

if doc_length == 0:
    print("document has no words, skipping.")
    sys.exit(0)

tf_dict = {}
for w in words:
    tf_dict[w] = tf_dict.get(w, 0) + 1

cluster = Cluster(['cassandra-server'])
session = cluster.connect('search_engine')

# check if the doc was indexed before to avoid inflating corpus stats
existing = session.execute("SELECT doc_id FROM docs WHERE doc_id=%s", (doc_id,)).one()

if existing:
    print(f"doc {doc_id} already in index — updating tf values only.")
    old = session.execute("SELECT length FROM docs WHERE doc_id=%s", (doc_id,)).one()
    old_length = old.length if old else 0
    # keep total_docs the same; adjust total_length for the new doc size
    stat = session.execute("SELECT total_docs, total_length FROM global_stats WHERE id=1").one()
    if stat:
        session.execute(
            "UPDATE global_stats SET total_length=%s WHERE id=1",
            (stat.total_length - old_length + doc_length,)
        )
else:
    stat = session.execute("SELECT total_docs, total_length FROM global_stats WHERE id=1").one()
    if stat:
        session.execute(
            "UPDATE global_stats SET total_docs=%s, total_length=%s WHERE id=1",
            (stat.total_docs + 1, stat.total_length + doc_length)
        )
    else:
        session.execute(
            "INSERT INTO global_stats (id, total_docs, total_length) VALUES (1, 1, %s)",
            (doc_length,)
        )

session.execute(
    "INSERT INTO docs (doc_id, title, length) VALUES (%s, %s, %s)",
    (doc_id, doc_title, doc_length)
)

for term, tf in tf_dict.items():
    session.execute(
        "INSERT INTO inverted_index (term, doc_id, tf) VALUES (%s, %s, %s)",
        (term, doc_id, tf)
    )
    if not existing:
        t_row = session.execute("SELECT df FROM terms WHERE term=%s", (term,)).one()
        if t_row:
            session.execute("UPDATE terms SET df=%s WHERE term=%s", (t_row.df + 1, term))
        else:
            session.execute("INSERT INTO terms (term, df) VALUES (%s, 1)", (term,))

session.shutdown()
cluster.shutdown()
print(f"{'updated' if existing else 'added'} [{doc_id}] '{doc_title}'.")
