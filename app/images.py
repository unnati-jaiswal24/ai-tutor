"""Diagram metadata and one-image semantic matching; refuse low-confidence matches."""
import json
import threading

import numpy as np

from . import config as C, llm

_lock = threading.Lock()
_cached_vectors = None


def load_images():
    items = json.loads((C.DATA_DIR / "images.json").read_text(encoding="utf-8"))
    for item in items:
        filename = item["filename"]
        if "/" in filename or "\\" in filename or not (C.STATIC_DIR / "images" / filename).is_file():
            raise ValueError(f"Missing or unsafe diagram: {filename}")
    return items


def image_text(item):
    return f"search_document: {item['title']}. {', '.join(item['keywords'])}. {item['description']}"


def build_image_index(items):
    global _cached_vectors
    with _lock:
        if _cached_vectors is None:
            _cached_vectors = llm.embed([image_text(item) for item in items])
        return _cached_vectors


def pick_image(question, answer_text, items, image_vectors, grounded=True):
    if not grounded or not items:
        return None
    qvec, avec = llm.embed([
        "search_query: " + question,
        "search_query: " + answer_text[:500],
    ])
    scores = 0.6 * (image_vectors @ qvec) + 0.4 * (image_vectors @ avec)
    text = (question + " " + answer_text).lower()
    for index, item in enumerate(items):
        # Small and capped lexical tie breaker.
        scores[index] += min(0.06, 0.03 * sum(k.lower() in text for k in item["keywords"]))
    winner = int(np.argmax(scores))
    if scores[winner] < C.IMG_MIN_SIM:
        return None
    item = items[winner]
    return {**item, "url": f"/static/images/{item['filename']}", "score": round(float(scores[winner]), 3)}
