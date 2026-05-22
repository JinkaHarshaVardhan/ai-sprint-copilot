from typing import Any, Dict, List

from graphrag.builder.graph_store import GraphStore


def extract_relations(
    store: GraphStore,
    sources: Dict[str, Any],
) -> List[Dict[str, Any]]:

    import re

    def slug(text: str, prefix: str) -> str:

        clean = re.sub(
            r"[^a-zA-Z0-9]+",
            "_",
            text or "unknown",
        ).strip("_")

        return f"{prefix}:{clean[:48]}" or f"{prefix}:unknown"

    for pr in sources.get("pull_requests", []):

        title = pr.get("title", "pr")

        pid = slug(title, "pr")

        if pr.get("repo"):

            store.add_relation(
                pid,
                "BELONGS_TO",
                slug(pr["repo"], "repo"),
            )

    for commit in sources.get("commits", []):

        author = commit.get("author", "")

        if author and commit.get("message"):

            did = slug(str(author), "developer")

            cid = slug(commit["message"][:80], "commit")

            if did in store.entities and cid in store.entities:

                store.add_relation(
                    did,
                    "WORKS_ON",
                    cid,
                )

                store.add_relation(
                    did,
                    "LINKED_TO",
                    cid,
                )

    for task in sources.get("tasks", []):

        title = task.get("title", "task")

        tid = slug(title, "task")

        lower = title.lower()

        if any(k in lower for k in ("feature", "implement", "add")):

            fid = slug(title, "feature")

            if fid not in store.entities:

                store.add_entity(
                    fid,
                    "Feature",
                    title,
                )

            store.add_relation(
                fid,
                "PART_OF",
                tid,
            )

        if "epic" in lower:

            eid = slug(title, "epic")

            if eid not in store.entities:

                store.add_entity(
                    eid,
                    "Epic",
                    title,
                )

            store.add_relation(
                tid,
                "PART_OF",
                eid,
            )

    return list(store.relations)
