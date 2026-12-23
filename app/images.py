"""Diagram metadata and one-image semantic matching; refuse low-confidence matches."""
import json
import re
import threading

import numpy as np

from . import config as C, llm

_lock = threading.Lock()
_cached_vectors = None
_cached_key = None


def load_images():
    items = json.loads((C.ROOT / "data" / "images.json").read_text(encoding="utf-8"))
    for item in items:
        filename = item["filename"]
        if "/" in filename or "\\" in filename or not (C.STATIC_DIR / "images" / filename).is_file():
            raise ValueError(f"Missing or unsafe diagram: {filename}")
    return items


def image_text(item):
    return f"search_document: {item['title']}. {', '.join(item['keywords'])}. {item['description']}"


def build_image_index(items):
    global _cached_vectors, _cached_key
    documents = tuple(image_text(item) for item in items)
    key = (C.EMBED_MODEL, documents)
    with _lock:
        if _cached_vectors is None or _cached_key != key:
            _cached_vectors = llm.embed(list(documents))
            _cached_key = key
        return _cached_vectors


def keyword_match(keyword, text):
    """Match complete words/phrases, regardless of case."""
    pattern = r"(?<!\w)" + r"\s+".join(re.escape(word) for word in keyword.split()) + r"(?!\w)"
    return bool(re.search(pattern, text, re.IGNORECASE))


def pick_image(question, answer_text, items, image_vectors, grounded=True):
    if not grounded or not items:
        return None
    qvec, avec = llm.embed([
        "search_query: " + question,
        "search_query: " + answer_text[:500],
    ])
    scores = 0.6 * (image_vectors @ qvec) + 0.4 * (image_vectors @ avec)
    for index, item in enumerate(items):
        # Prefer explicit topic mentions in the student's question; avoid
        # substring matches such as "bell" inside "belligerent".
        q_match = any(keyword_match(k, question) for k in item["keywords"])
        a_match = any(keyword_match(k, answer_text) for k in item["keywords"])
        scores[index] += 0.04 * q_match + 0.02 * a_match
    winner = int(np.argmax(scores))
    if scores[winner] < C.IMG_MIN_SIM:
        return None
    item = items[winner]
    return {**item, "url": f"/static/images/{item['filename']}", "score": round(float(scores[winner]), 3)}
