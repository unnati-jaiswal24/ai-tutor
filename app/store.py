"""Save topic chunks/vectors and load them after restart."""
import json
import re
import threading

import numpy as np

from . import config as C

_cache = {}
_lock = threading.Lock()


def tdir(topic_id: str):
    if not isinstance(topic_id, str) or not re.fullmatch(r"[a-zA-Z0-9]{1,64}", topic_id):
        raise ValueError("Invalid topicId")
    return C.DATA_DIR / topic_id


def save(topic_id, chunks, vectors):
    directory = tdir(topic_id)
    directory.mkdir(parents=True, exist_ok=False)
    (directory / "chunks.json").write_text(json.dumps(chunks, ensure_ascii=False), encoding="utf-8")
    np.save(directory / "vectors.npy", vectors.astype(np.float32))
    with _lock:
        _cache[topic_id] = (chunks, vectors.astype(np.float32))


def load(topic_id):
    directory = tdir(topic_id)
    with _lock:
        if topic_id in _cache:
            return _cache[topic_id]
    if not (directory / "chunks.json").exists() or not (directory / "vectors.npy").exists():
        return None
    chunks = json.loads((directory / "chunks.json").read_text(encoding="utf-8"))
    vectors = np.load(directory / "vectors.npy", allow_pickle=False)
    with _lock:
        _cache[topic_id] = (chunks, vectors)
    return chunks, vectors
