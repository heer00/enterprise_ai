import json
import hashlib
from pathlib import Path
from tqdm import tqdm

INPUT = Path("data/cleaned/kubernetes_cleaned.jsonl")
OUTPUT = Path("data/cleaned/kubernetes_deduped.jsonl")

seen_hashes = set()
kept = 0
removed = 0

with open(INPUT, "r", encoding="utf-8") as infile, \
     open(OUTPUT, "w", encoding="utf-8") as outfile:

    for line in tqdm(infile):
        record = json.loads(line)

        content = record["content"]

        content_hash = hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

        if content_hash in seen_hashes:
            removed += 1
            continue

        seen_hashes.add(content_hash)

        outfile.write(json.dumps(record) + "\n")
        kept += 1

print(f"Docs kept: {kept}")
print(f"Duplicates removed: {removed}")