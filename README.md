# Big Data Assignment 2 — Simple Search Engine

## Overview

A simple search engine built on three technologies:

| Component | Technology | Role |
|-----------|------------|------|
| Indexer | Hadoop MapReduce (Streaming) | Tokenise documents, compute TF/IDF statistics |
| Storage | Cassandra | Persist vocabulary, inverted index, document metadata |
| Ranker | PySpark RDD (YARN) | Read index from Cassandra, calculate BM25, return top-10 |

The corpus is ~1 000 Wikipedia article snippets (plain-text files, `<id>_<title>.txt`).

---

## Quick Start

### Prerequisites

- Docker ≥ 24
- Docker Compose ≥ 2

### Run the full pipeline

```bash
git clone <this-repo>
cd big-data-assignment2
docker compose up
```

The master container will automatically:

1. Start HDFS, YARN and the MapReduce history server
2. Create a Python virtual environment and install dependencies
3. Wait until Cassandra is ready
4. Upload the document corpus to HDFS
5. Run the MapReduce indexer and persist results in Cassandra
6. Execute a test query and print the top-10 results

You can follow the progress in the container log:

```bash
docker logs -f cluster-master
```

Web UIs (available while containers are running):

| UI | URL |
|----|-----|
| YARN Resource Manager | http://localhost:8088 |
| HDFS NameNode | http://localhost:9870 |
| Spark History Server | http://localhost:18080 |
| MapReduce History Server | http://localhost:19888 |

---

## Manual Operations

### Open a shell on the master node

```bash
docker exec -it cluster-master bash
cd /app
source .venv/bin/activate
```

### Run a custom search query

```bash
bash search.sh "machine learning neural network"
```

### Re-index the corpus

```bash
bash index.sh
```

### Index a new document from the local file system

```bash
# File must be named <doc_id>_<doc_title>.txt
bash add_to_index.sh /path/to/12345_My_Article.txt
```

---

## Repository Layout

```
big-data-assignment2/
├── docker-compose.yml          Cluster definition (master + 1 worker + Cassandra)
├── README.md                   This file
├── report.md                   Assignment report (design choices + results)
├── LOG.md                      Step-by-step work log
└── app/
    ├── app.sh                  Container entrypoint — orchestrates everything
    ├── start-services.sh       Starts HDFS, YARN, history server
    ├── prepare_data.sh         Uploads corpus to HDFS, runs prepare_data.py
    ├── prepare_data.py         PySpark: reads /data/*.txt → /input/data TSV
    ├── create_index.sh         Runs the MapReduce streaming job
    ├── store_index.sh          Loads MapReduce output into Cassandra
    ├── store_index.py          PySpark: parses MR output, writes Cassandra tables
    ├── index.sh                Calls create_index.sh then store_index.sh
    ├── search.sh               Submits query.py to YARN
    ├── query.py                BM25 ranker (PySpark RDD API)
    ├── add_to_index.sh         Incrementally index a single file
    ├── add_to_index.py         Python: update Cassandra tables for one document
    ├── app.py                  Cassandra probe (verify keyspace after indexing)
    ├── requirements.txt        Python dependencies
    ├── data/                   ~1 000 Wikipedia article text files
    └── mapreduce/
        ├── mapper1.py          Hadoop Streaming mapper
        └── reducer1.py         Hadoop Streaming reducer
```
