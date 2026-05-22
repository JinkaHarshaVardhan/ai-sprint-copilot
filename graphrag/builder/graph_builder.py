from typing import Any, Dict, Optional

from graphrag.builder.community_detector import detect_communities
from graphrag.builder.embedding_manager import build_embeddings
from graphrag.builder.entity_extractor import extract_entities
from graphrag.builder.graph_store import GraphStore, get_graph_store
from graphrag.builder.relation_extractor import extract_relations
from graphrag.builder.summary_generator import (
    generate_community_summaries,
)


class GraphBuilder:

    def __init__(self, store: Optional[GraphStore] = None):

        self.store = store or get_graph_store()

    def build_from_sources(
        self,
        sources: Dict[str, Any],
    ) -> GraphStore:

        self.store.clear()

        extract_entities(self.store, sources)

        extract_relations(self.store, sources)

        detect_communities(self.store)

        generate_community_summaries(self.store)

        build_embeddings(self.store)

        self.store.metadata = {
            "project": sources.get("project_name", ""),
            "repos": sources.get("repos", []),
            "built": True,
        }

        return self.store

    def collect_sources(self) -> Dict[str, Any]:

        from scripts.backend.project_config.project_context import (
            get_project_context,
        )

        from scripts.backend.services.github_service import (
            get_commits,
            get_contributors,
            get_pull_requests,
        )

        from scripts.backend.services.plane_service import get_tasks

        from scripts.memory.memory_manager import get_memory_manager

        project = get_project_context()

        memory = get_memory_manager()

        sources = {
            "project_name": project.name,
            "repos": list(project.repos),
            "commits": [],
            "pull_requests": [],
            "contributors": [],
            "tasks": [],
            "alerts": [],
            "memory_history": memory.get_history(),
        }

        try:

            sources["commits"] = get_commits()

            sources["pull_requests"] = get_pull_requests()

            sources["contributors"] = get_contributors()

        except Exception:

            pass

        try:

            sources["tasks"] = get_tasks()

        except Exception:

            pass

        return sources

    def build(self) -> GraphStore:

        return self.build_from_sources(
            self.collect_sources()
        )
