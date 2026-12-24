import re
import math
from pathlib import Path

SHOP_DIR = Path(__file__).resolve().parent.parent / "shop"

DOCUMENTS = ["rules.md", "courses.md"]

STOP_WORDS = {
    "какой", "какая", "какие", "который",
    "расскажи", "пожалуйста", "можно",
    "этот", "этого", "курс", "курса"
}


def tokenize(text):
    words = re.findall(r"\w+", text.lower())

    return {
        word[:4]
        for word in words
        if len(word) >= 3 and word not in STOP_WORDS
    }


def load_chunks():
    chunks = []

    for filename in DOCUMENTS:
        text = (SHOP_DIR / filename).read_text(
            encoding="utf-8"
        )

        sections = re.split(
            r"(?m)(?=^##\s+)",
            text
        )

        for section in sections:
            section = section.strip()

            if not section:
                continue

            title = section.splitlines()[0].lstrip("#").strip()

            chunks.append({
                "source": filename,
                "title": title,
                "text": section,
                "terms": tokenize(section),
                "title_terms": tokenize(title)
            })

    return chunks


def search_documents(query: str, top_k: int = 3):
    chunks = load_chunks()
    query_terms = tokenize(query)

    if not query_terms:
        return {"results": []}

    ranked = []

    for chunk in chunks:
        score = 0.0

        for term in query_terms:
            frequency = sum(
                term in item["terms"]
                for item in chunks
            )

            idf = math.log(
                (len(chunks) + 1) / (frequency + 1)
            ) + 1

            if term in chunk["terms"]:
                score += idf

            if term in chunk["title_terms"]:
                score += 2 * idf

        if score > 0:
            ranked.append({
                "source": chunk["source"],
                "title": chunk["title"],
                "text": chunk["text"],
                "score": round(score, 3)
            })

    ranked.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return {"results": ranked[:top_k]}
