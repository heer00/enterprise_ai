from pathlib import Path
import json

DOCS_PATH = Path("data/raw/website/content/en/docs")
OUTPUT = Path("data/parsed/kubernetes_docs.jsonl")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

allowed_dirs = [
    "concepts",
    "tasks",
    "reference",
    "tutorials",
    "setup"
]

files = []

for folder in allowed_dirs:
    files.extend((DOCS_PATH / folder).rglob("*.md"))
print(f"Found {len(files)} markdown files")

with open(OUTPUT, "w", encoding="utf-8") as out:
    for file in files:
        try:
            content = file.read_text(encoding="utf-8", errors="ignore")

            record = {
                "source": "kubernetes",
                "path": str(file),
                "content": content
            }

            out.write(json.dumps(record) + "\n")

        except Exception as e:
            print(f"Error: {file} -> {e}")

print("Parsing complete.")