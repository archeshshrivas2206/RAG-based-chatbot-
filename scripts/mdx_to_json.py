# scripts/mdx_to_json.py

import os
import re
import json

DOCS_DIR = "../docs"
OUTPUT_FILE = "../data/metadata.json"

documents = []

for filename in os.listdir(DOCS_DIR):

    if not filename.endswith(".mdx"):
        continue

    filepath = os.path.join(DOCS_DIR, filename)

    with open(filepath, "r", encoding="utf-8") as file:
        content = file.read()
    # extract search description comment

    description_match = re.search(
    r"\{/\*\s*SEARCH_DESCRIPTION:\s*(.*?)\s*\*/\}",
    content,
    re.DOTALL | re.IGNORECASE
)

    description = (
        description_match.group(1).strip()
        if description_match
        else ""
    )

    # remove frontmatter
    content = re.sub(
        r"^---.*?---\s*",
        "",
        content,
        flags=re.DOTALL
    )

    # extract first heading as title
    title_match = re.search(
        r"^#\s+(.*)",
        content,
        re.MULTILINE
    )

    title = (
        title_match.group(1)
        if title_match
        else filename.replace(".mdx", "")
    )
    # extract headings

    headings = re.findall(
        r"^(#{2,6})\s+(.*)$",
        content,
        re.MULTILINE
    )

    headings = [
        heading_text.strip()
        for _, heading_text in headings
    ]

    documents.append({
    "filename": filename,
    "title": title,
    "description": description,
    "headings": headings
})

os.makedirs("../data", exist_ok=True)

with open(
    OUTPUT_FILE,
    "w",
    encoding="utf-8"
) as file:
    json.dump(
        documents,
        file,
        indent=4,
        ensure_ascii=False
    )

print(
    f"{len(documents)} documents converted."
)   