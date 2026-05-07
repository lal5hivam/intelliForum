import logging

import numpy as np
from flask import current_app
from sklearn.feature_extraction.text import HashingVectorizer


LOGGER = logging.getLogger(__name__)
EMBEDDING_DIMS = 128

_hashing_vectorizer = HashingVectorizer(
    n_features=EMBEDDING_DIMS,
    alternate_sign=False,
    norm="l2",
    ngram_range=(1, 2),
    stop_words="english",
)
_sentence_model = None
_sentence_model_checked = False


def _sentence_transformer():
    global _sentence_model, _sentence_model_checked
    if _sentence_model_checked:
        return _sentence_model
    _sentence_model_checked = True
    if not current_app.config.get("ENABLE_SENTENCE_TRANSFORMERS"):
        return None
    try:
        from sentence_transformers import SentenceTransformer

        _sentence_model = SentenceTransformer("all-MiniLM-L6-v2")
    except Exception as exc:  # pragma: no cover - optional path
        LOGGER.warning("Falling back to hashing embeddings: %s", exc)
        _sentence_model = None
    return _sentence_model


def embed_text(text):
    text = (text or "").strip()
    if not text:
        return [0.0] * EMBEDDING_DIMS

    model = _sentence_transformer()
    if model:
        vector = model.encode([text], normalize_embeddings=True)[0]
        return [float(item) for item in vector]

    vector = _hashing_vectorizer.transform([text]).toarray()[0]
    return [float(item) for item in vector]


def cosine_similarity(vector_a, vector_b):
    if not vector_a or not vector_b:
        return 0.0
    a = np.array(vector_a, dtype=float)
    b = np.array(vector_b, dtype=float)
    limit = min(a.size, b.size)
    if limit == 0:
        return 0.0
    a = a[:limit]
    b = b[:limit]
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def semantic_similarity(text_a, text_b):
    return cosine_similarity(embed_text(text_a), embed_text(text_b))
