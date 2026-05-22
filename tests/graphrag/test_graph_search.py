from graphrag.builder.embedding_manager import build_embeddings
from graphrag.builder.entity_extractor import extract_entities
from graphrag.builder.graph_store import GraphStore
from graphrag.builder.query_router import QueryRouter, SearchMode


def _build_store(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    build_embeddings(store)

    return store


def test_local_search_returns_entities(sample_sources):

    store = _build_store(sample_sources)

    router = QueryRouter(store)

    result = router.local_search("addition operation")

    assert result["mode"] == SearchMode.LOCAL.value

    assert len(result["entities"]) >= 1


def test_global_search_returns_communities(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    from graphrag.builder.community_detector import detect_communities

    detect_communities(store)

    router = QueryRouter(store)

    result = router.global_search("sprint themes")

    assert result["mode"] == SearchMode.GLOBAL.value

    assert len(result["communities"]) >= 1


def test_drift_search_merges_local_and_global(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    from graphrag.builder.community_detector import detect_communities

    detect_communities(store)

    build_embeddings(store)

    router = QueryRouter(store)

    result = router.drift_search("developer overdue")

    assert result["mode"] == SearchMode.DRIFT.value

    assert result["entities"]

    assert result["communities"] or result["community_summary"]
