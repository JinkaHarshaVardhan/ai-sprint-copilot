from fastapi import APIRouter, Query

from agents.graph.graph_agent import run_graph_agent
from graphrag.builder.graph_builder import GraphBuilder
from graphrag.builder.graph_store import get_graph_store
from graphrag.builder.query_router import QueryRouter

router = APIRouter(tags=["GraphRAG"])


@router.get("/graphrag")
def get_graph_snapshot():

    store = get_graph_store()

    if not store.entities:

        GraphBuilder().build()

    return get_graph_store().to_dict()


@router.post("/graphrag/build")
def build_graph():

    store = GraphBuilder().build()

    return store.to_dict()


@router.get("/graphrag/query")
def query_graph(
    q: str = Query(default="sprint"),
    mode: str = Query(default="local"),
):

    GraphBuilder().build()

    result = run_graph_agent(q, mode=mode)

    return result
