import json
from pathlib import Path
from tqdm import tqdm

INPUT = Path("data/cleaned/kubernetes_deduped.jsonl")
OUTPUT = Path("data/cleaned/kubernetes_chunked.jsonl")

CHUNK_SIZE = 1200
OVERLAP = 200


def chunk_text(text, chunk_size=CHUNK_SIZE, overlap=OVERLAP):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]

        if chunk.strip():
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


chunk_count = 0
doc_count = 0

with open(INPUT, "r", encoding="utf-8") as infile, \
     open(OUTPUT, "w", encoding="utf-8") as outfile:

    for line in tqdm(infile):
        record = json.loads(line)

        chunks = chunk_text(record["content"])

        for idx, chunk in enumerate(chunks):
            chunk_record = {
                "source": record["source"],
                "path": record["path"],
                "title": record["title"],
                "chunk_id": idx,
                "content": chunk
            }

            outfile.write(json.dumps(chunk_record) + "\n")
            chunk_count += 1

        doc_count += 1

print(f"Documents processed: {doc_count}")
print(f"Chunks created: {chunk_count}")