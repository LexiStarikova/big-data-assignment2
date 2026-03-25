#!/usr/bin/env python3
import sys

current_word = None
doc_list = []
total_docs = 0
total_length = 0

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split('\t')
    key = parts[0]

    if key == "__DOC__":
        if len(parts) == 4:
            print(f"DOC\t{parts[1]}\t{parts[2]}\t{parts[3]}")
        continue

    if key == "__STAT__":
        if len(parts) == 3:
            total_docs += int(parts[1])
            total_length += int(parts[2])
        continue

    term = key
    if len(parts) == 3:
        doc_id = parts[1]
        tf = parts[2]

        if current_word == term:
            doc_list.append((doc_id, tf))
        else:
            # new term arrived — flush the previous one
            if current_word:
                df = len(doc_list)
                print(f"TERM\t{current_word}\t{df}")
                for d_id, d_tf in doc_list:
                    print(f"INDEX\t{current_word}\t{d_id}\t{d_tf}")
            current_word = term
            doc_list = [(doc_id, tf)]

# flush the last term
if current_word:
    df = len(doc_list)
    print(f"TERM\t{current_word}\t{df}")
    for d_id, d_tf in doc_list:
        print(f"INDEX\t{current_word}\t{d_id}\t{d_tf}")

if total_docs > 0:
    print(f"STAT\t{total_docs}\t{total_length}")
