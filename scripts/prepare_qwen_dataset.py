import json
from pathlib import Path
from tqdm import tqdm

INPUT = Path("data/cleaned/kubernetes_chunked.jsonl")
OUTPUT = Path("data/training/qwen_sft.jsonl")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)


def create_prompt(title):
    if title:
        return f"Explain the enterprise concept: {title}"
    return "Explain this enterprise documentation."


count = 0

with open(INPUT, "r", encoding="utf-8") as infile, \
     open(OUTPUT, "w", encoding="utf-8") as outfile:

    for line in tqdm(infile):
        record = json.loads(line)

        title = record.get("title", "")
        content = record["content"].strip()

        if len(content) < 200:
            continue

        sample = {
            "messages": [
                {
                    "role": "user",
                    "content": create_prompt(title)
                },
                {
                    "role": "assistant",
                    "content": content
                }
            ]
        }

        outfile.write(json.dumps(sample) + "\n")
        count += 1

print(f"Training examples created: {count}")