from graphrag.builder.entity_extractor import extract_entities
from graphrag.builder.graph_store import GraphStore


def test_extract_core_entity_types(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    types = {e["type"] for e in store.entities.values()}

    assert "Developer" in types

    assert "Task" in types

    assert "Repo" in types

    assert "Commit" in types

    assert "PR" in types

    assert "Sprint" in types

    assert "Risk" in types


def test_extract_developer_from_contributor(sample_sources):

    store = GraphStore()

    extract_entities(store, sample_sources)

    developers = store.entities_by_type("Developer")

    assert any(
        "harsha" in d["name"].lower()
        for d in developers
    )
