import re
from rank_bm25 import BM25Okapi
import numpy as np

STOP_WORDS = {
    'how', 'to', 'is', 'are', 'the', 'a', 'an', 'of', 'for', 'in', 
    'on', 'at', 'with', 'without', 'by', 'from', 'up', 'down', 
    'off', 'over', 'under', 'above', 'below', 'between', 'among',
    'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her',
    'us', 'them', 'my', 'your', 'his', 'her', 'our', 'their',
    'do', 'does', 'did', 'have', 'has', 'had', 'can', 'will', 'would',
    'should', 'could', 'may', 'might', 'must','what'
}

def preprocess_for_bm25(text):
    """Clean and tokenize text with stop word removal (for BM25)"""
    words = re.findall(r'\b\w+\b', text.lower())
    return [word for word in words if word not in STOP_WORDS]




def split_into_sections(content, filename):

    sections = []

    lines = content.splitlines()

    current_parent = None
    current_section = None
    current_content = []

    for line in lines:

        # H1 = document boundary
        if re.match(r"^#\s+", line) and not re.match(r"^##", line):

            if current_section:
                sections.append({
                    "filename": filename,
                    "parent_section": current_parent,
                    "section_title": current_section,
                    "content": "\n".join(current_content).strip()
                })

            current_parent = None
            current_section = None
            current_content = []

        # H2 = parent section
        elif re.match(r"^##\s+", line):

            if current_section:
                sections.append({
                    "filename": filename,
                    "parent_section": current_parent,
                    "section_title": current_section,
                    "content": "\n".join(current_content).strip()
                })

            current_parent = re.sub(r"^##\s+", "", line).strip()
            current_section = current_parent
            current_content = []

        # H3 = child section
        elif re.match(r"^###\s+", line):

            if current_section:
                sections.append({
                    "filename": filename,
                    "parent_section": current_parent,
                    "section_title": current_section,
                    "content": "\n".join(current_content).strip()
                })

            current_section = re.sub(r"^###\s+", "", line).strip()
            current_content = []

        else:
            current_content.append(line)

    # Save final section
    if current_section:
        sections.append({
            "filename": filename,
            "parent_section": current_parent,
            "section_title": current_section,
            "content": "\n".join(current_content).strip()
        })

    return sections

def search_sections(query, sections, top_k=3):

    corpus = []

    for section in sections:

        text = (
            section["section_title"] + " "
            + section["section_title"] + " "
            + section["content"]
        )

        corpus.append(
            preprocess_for_bm25(text)
        )

    bm25 = BM25Okapi(corpus)

    query_tokens = preprocess_for_bm25(query)

    scores = bm25.get_scores(query_tokens)

    top_indices = np.argsort(scores)[::-1][:top_k]

    results = []

    for idx in top_indices:

        results.append({
            "section_title":
                sections[idx]["section_title"],

            "parent_section":
                sections[idx]["parent_section"],

            "content":
                sections[idx]["content"],

            "score":
                scores[idx]
        })

    return results

def get_relevant_sections(query, filenames, top_k=3):

    all_sections = []

    for filename in filenames:

        filepath = f"docs/{filename}"

        try:

            with open(
                filepath,
                "r",
                encoding="utf-8"
            ) as f:

                content = f.read()

            sections = split_into_sections(
                content,
                filename
            )

            all_sections.extend(sections)

        except Exception as e:

            print(
                f"Error loading {filename}: {e}"
            )

    if not all_sections:
        return []

    return search_sections(
        query,
        all_sections,
        top_k
    )

if __name__ == "__main__":

    query = "how do i add payment"

    filenames = [
        "cinvoices.mdx",
        "dpayments.mdx"
    ]

    results = get_relevant_sections(
        query,
        filenames,
        top_k=3
    )

    print("\n")
    print("=" * 70)
    print("QUERY:", query)
    print("=" * 70)

    for result in results:

        print("\n")
        print("SECTION :", result["section_title"])
        print("PARENT  :", result["parent_section"])
        print("SCORE   :", round(result["score"], 4))
        print("-" * 50)

        preview = (
            result["content"][:250]
            .replace("\n", " ")
        )

        print(preview)