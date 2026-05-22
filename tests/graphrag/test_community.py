from graphrag.builder.community_detector import detect_communities
from graphrag.builder.entity_extractor import extract_entities
from graphrag.builder.graph_store import GraphStore
from graphrag.builder.summary_generator import (
    generate_community_summaries,
)


def test_community_detection_labels(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    communities = detect_communities(store)

    labels = {c["label"].lower() for c in communities}

    assert "backend" in labels or "testing" in labels or "risk" in labels


def test_community_summaries_generated(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    detect_communities(store)

    summaries = generate_community_summaries(store)

    assert len(summaries) >= 1

    for community in store.communities.values():

        assert community.get("summary")
