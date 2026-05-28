import json
import requests
from pathlib import Path
from tqdm import tqdm
MAX_SAMPLES = 500
INPUT = Path("data/cleaned/kubernetes_chunked.jsonl")
OUTPUT = Path("data/training/qwen_synthetic.jsonl")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL = "qwen2.5:1.5b"

PROMPT_TEMPLATE = """
Generate ONE instruction and response.

Output format EXACTLY:

INSTRUCTION: <instruction>
RESPONSE: <response>

Text:
{chunk}
"""


def generate_examples(chunk):

    prompt = PROMPT_TEMPLATE.format(
        chunk=chunk[:1200]
    )

    response = requests.post(
        OLLAMA_URL,
        json={
            "model": MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.3,
                "num_predict": 200
            }
        }
    )

    result = response.json()["response"]

    return result


count = 0
skipped = 0

with open(INPUT, "r", encoding="utf-8") as infile, \
     open(OUTPUT, "w", encoding="utf-8") as outfile:

    for idx, line in enumerate(tqdm(infile)):
        if idx >= MAX_SAMPLES:
            break
        try:

            record = json.loads(line)

            chunk = record["content"]

            if len(chunk) < 300:
                skipped += 1
                continue

            generated = generate_examples(chunk)

            if "INSTRUCTION:" not in generated or "RESPONSE:" not in generated:
                skipped += 1
                continue

            parts = generated.split("RESPONSE:")

            instruction = (
                parts[0]
                .replace("INSTRUCTION:", "")
                .strip()
            )

            response = parts[1].strip()

            if len(instruction) < 5:
                skipped += 1
                continue

            if len(response) < 20:
                skipped += 1
                continue

            sample = {
                "messages": [
                    {
                        "role": "user",
                        "content": instruction
                    },
                    {
                        "role": "assistant",
                        "content": response
                    }
                ]
            }

            outfile.write(
                json.dumps(sample, ensure_ascii=False) + "\n"
            )

            count += 1

        except Exception as e:
            print("ERROR:", e)
            skipped += 1

print(f"Generated examples: {count}")
print(f"Skipped examples: {skipped}")