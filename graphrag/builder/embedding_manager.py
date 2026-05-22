import math
import re
from typing import Any, Dict, List

from graphrag.builder.graph_store import GraphStore


def _tokenize(text: str) -> List[str]:

    return re.findall(r"[a-z0-9]+", (text or "").lower())


def _vectorize(tokens: List[str]) -> Dict[str, float]:

    counts: Dict[str, float] = {}

    for token in tokens:

        counts[token] = counts.get(token, 0.0) + 1.0

    norm = math.sqrt(sum(v * v for v in counts.values())) or 1.0

    return {k: v / norm for k, v in counts.items()}


def _similarity(
    a: Dict[str, float],
    b: Dict[str, float],
) -> float:

    return sum(
        a.get(k, 0.0) * b.get(k, 0.0)
        for k in set(a) | set(b)
    )


def build_embeddings(store: GraphStore):

    for entity_id, entity in store.entities.items():

        text = (
            f"{entity.get('name')} "
            f"{entity.get('type')} "
            f"{entity.get('community', '')}"
        )

        vec = _vectorize(_tokenize(text))

        store.embeddings[entity_id] = list(vec.items())


def search_entities(
    store: GraphStore,
    query: str,
    limit: int = 10,
) -> List[Dict[str, Any]]:

    query_vec = _vectorize(_tokenize(query))

    scored = []

    for entity_id, entity in store.entities.items():

        emb = store.embeddings.get(entity_id, [])

        entity_vec = dict(emb)

        score = _similarity(query_vec, entity_vec)

        if score > 0:

            scored.append((score, entity))

    scored.sort(key=lambda x: x[0], reverse=True)

    return [e for _, e in scored[:limit]]
