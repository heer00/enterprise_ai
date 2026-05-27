import json
import re
from pathlib import Path
from tqdm import tqdm

INPUT = Path("data/parsed/kubernetes_docs.jsonl")
OUTPUT = Path("data/cleaned/kubernetes_cleaned.jsonl")

OUTPUT.parent.mkdir(parents=True, exist_ok=True)


def remove_frontmatter(text):
    return re.sub(r"^---.*?---\s*", "", text, flags=re.DOTALL)


def remove_code_blocks(text):
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def remove_hugo_templates(text):
    text = re.sub(r"\{\{.*?\}\}", "", text, flags=re.DOTALL)
    return text


def remove_html_tags(text):
    return re.sub(r"<[^>]+>", "", text)


def remove_markdown_links(text):
    return re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)


def remove_markdown_symbols(text):
    text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_>`]", "", text)
    return text


def normalize_whitespace(text):
    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def should_skip(record, content):
    path = record["path"].lower()

    skip_keywords = [
        "test.md",
        "smoke",
        "lorem ipsum"
    ]

    for word in skip_keywords:
        if word in path or word in content.lower():
            return True

    if len(content) < 150:
        return True

    return False


def extract_title(text):
    sentences = text.split(".")
    if sentences:
        return sentences[0][:200]
    return "Untitled"


cleaned_count = 0
skipped_count = 0

with open(INPUT, "r", encoding="utf-8") as infile, \
     open(OUTPUT, "w", encoding="utf-8") as outfile:

    for line in tqdm(infile):
        record = json.loads(line)

        content = record["content"]

        content = remove_frontmatter(content)
        content = remove_code_blocks(content)
        content = remove_hugo_templates(content)
        content = remove_html_tags(content)
        content = remove_markdown_links(content)
        content = remove_markdown_symbols(content)
        content = normalize_whitespace(content)

        if should_skip(record, content):
            skipped_count += 1
            continue

        cleaned = {
            "source": record["source"],
            "path": record["path"],
            "title": extract_title(content),
            "content": content
        }

        outfile.write(json.dumps(cleaned) + "\n")
        cleaned_count += 1

print(f"Cleaned docs saved: {cleaned_count}")
print(f"Skipped docs: {skipped_count}")