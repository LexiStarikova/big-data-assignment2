#!/bin/bash
if [ -z "$1" ]; then
    echo "usage: bash add_to_index.sh <path/to/docid_title.txt>"
    exit 1
fi

source .venv/bin/activate
python add_to_index.py "$1"
