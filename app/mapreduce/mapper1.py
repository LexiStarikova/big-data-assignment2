#!/usr/bin/env python3
import sys
import re

for line in sys.stdin:
    parts = line.strip().split('\t')
    if len(parts) < 3:
        continue
    doc_id = parts[0]
    title = parts[1]
    text = parts[2]

    words = re.findall(r'[a-zA-Z0-9]+', text.lower())
    doc_length = len(words)

    print(f"__DOC__\t{doc_id}\t{title}\t{doc_length}")
    print(f"__STAT__\t1\t{doc_length}")

    word_counts = {}
    for w in words:
        word_counts[w] = word_counts.get(w, 0) + 1

    for w, count in word_counts.items():
        print(f"{w}\t{doc_id}\t{count}")
