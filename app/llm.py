"""Ollama embedding/chat wrappers; deterministic FAKE_MODELS for smoke testing."""
import hashlib
import re

import httpx
import numpy as np

from . import config as C


class ModelUnavailable(RuntimeError):
    pass


def _fake_embed(text: str) -> np.ndarray:
    v = np.zeros(256, dtype=np.float32)
    for word in re.findall(r"[a-z]{3,}", text.lower()):
        index = int(hashlib.md5(word.encode()).hexdigest(), 16) % len(v)
        v[index] += 1
    return v


def embed(texts: list[str]) -> np.ndarray:
    if not texts:
        raise ValueError("Embedding input cannot be empty")
    if C.FAKE_MODELS:
        matrix = np.stack([_fake_embed(t) for t in texts])
    else:
        try:
            response = httpx.post(f"{C.OLLAMA_URL}/api/embed", json={
                "model": C.EMBED_MODEL, "input": texts
            }, timeout=120)
            response.raise_for_status()
            matrix = np.asarray(response.json()["embeddings"], dtype=np.float32)
        except (httpx.HTTPError, KeyError, ValueError) as exc:
            raise ModelUnavailable("Embedding model unavailable. Start Ollama and pull nomic-embed-text.") from exc
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / np.where(norms == 0, 1, norms)


def chat(system: str, user: str) -> str:
    if C.FAKE_MODELS:
        # Explicitly a plumbing stub, not a grounded model.
        return "[FAKE MODE — not a real answer] Retrieved chapter context is available for testing."
    try:
        response = httpx.post(f"{C.OLLAMA_URL}/api/chat", json={
            "model": C.CHAT_MODEL,
            "stream": False,
            "options": {"temperature": 0.2, "num_ctx": 4096},
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }, timeout=180)
        response.raise_for_status()
        return response.json()["message"]["content"].strip()
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise ModelUnavailable("Chat model unavailable. Start Ollama and pull llama3.2:3b.") from exc
