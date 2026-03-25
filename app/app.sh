#!/bin/bash

service ssh restart

bash start-services.sh

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# pack the venv so yarn executors can use it too
venv-pack -f -o .venv.tar.gz

# cassandra starts in parallel and can take a while — wait until it accepts connections
echo "waiting for cassandra..."
until python3 - <<'PYEOF' 2>/dev/null
from cassandra.cluster import Cluster
import sys
try:
    c = Cluster(['cassandra-server'])
    s = c.connect()
    s.shutdown()
    c.shutdown()
except Exception:
    sys.exit(1)
PYEOF
do
    echo "  not ready, retrying in 5s..."
    sleep 5
done
echo "cassandra is up."

bash prepare_data.sh
bash index.sh
bash search.sh "this is a query!"

# keep the container alive so web UIs remain accessible
tail -f /dev/null
