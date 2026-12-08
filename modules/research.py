
import re
from collections import Counter


STOPWORDS = {
    "the", "is", "are", "was", "were", "a", "an",
    "and", "or", "but", "to", "of", "in", "on",
    "for", "with", "by", "as", "at", "from", "that",
    "this", "it", "be", "has", "have", "had", "will",
    "can", "could", "would", "should", "their", "they",
    "them", "its", "which", "who", "what", "when",
    "where", "how", "about", "into", "than", "then"
}


def extract_keywords(text, limit=10):
    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())

    filtered = [
        word for word in words
        if word not in STOPWORDS
    ]

    counts = Counter(filtered)

    return counts.most_common(limit)


def summarize_text(text, max_sentences=5):
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    sentences = [
        s.strip() for s in sentences if len(s.strip()) > 20
    ]

    if not sentences:
        return "Please provide a longer research document."

    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    words = re.findall(r"\b[a-zA-Z]{3,}\b", text.lower())

    frequency = Counter(
        word for word in words
        if word not in STOPWORDS
    )

    scored = []

    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(
            r"\b[a-zA-Z]{3,}\b",
            sentence.lower()
        )

        score = sum(
            frequency[word] for word in sentence_words
        )

        scored.append((score, index, sentence))

    selected = sorted(
        scored,
        key=lambda item: item[0],
        reverse=True
    )[:max_sentences]

    selected.sort(key=lambda item: item[1])

    return " ".join(
        sentence for _, _, sentence in selected
    )


def generate_research_brief(topic, text):
    if not text.strip():
        return None

    return {
        "topic": topic,
        "summary": summarize_text(text),
        "keywords": extract_keywords(text),
        "word_count": len(text.split()),
        "character_count": len(text)
    }
