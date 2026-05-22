from graphrag.builder.entity_extractor import extract_entities
from graphrag.builder.graph_store import GraphStore
from graphrag.builder.relation_extractor import extract_relations


def test_works_on_and_blocked_by_relations(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    extract_relations(store, sample_sources)

    relations = {r["relation"] for r in store.relations}

    assert "WORKS_ON" in relations or "ASSIGNED_TO" in relations

    assert "BLOCKED_BY" in relations

    assert "BELONGS_TO" in relations or "PART_OF" in relations


def test_relation_endpoints_exist(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    extract_relations(store, sample_sources)

    for rel in store.relations:

        assert rel["source"] in store.entities

        assert rel["target"] in store.entities
