import re
from typing import Any, Dict, List

from graphrag.builder.graph_store import GraphStore


def _slug(text: str, prefix: str) -> str:

    clean = re.sub(r"[^a-zA-Z0-9]+", "_", text or "unknown").strip("_")

    return f"{prefix}:{clean[:48]}" or f"{prefix}:unknown"


def extract_entities(
    store: GraphStore,
    sources: Dict[str, Any],
) -> List[Dict[str, Any]]:

    project = sources.get("project_name", "sprint")

    sprint_id = _slug(project, "sprint")

    store.add_entity(
        sprint_id,
        "Sprint",
        project,
        source="project",
    )

    repos = sources.get("repos", [])

    for repo_name in repos:

        rid = _slug(repo_name, "repo")

        store.add_entity(
            rid,
            "Repo",
            repo_name,
            source="github",
        )

        store.add_relation(
            sprint_id,
            "PART_OF",
            rid,
        )

    for commit in sources.get("commits", []):

        msg = commit.get("message", "commit")[:80]

        cid = _slug(msg, "commit")

        store.add_entity(
            cid,
            "Commit",
            msg,
            author=commit.get("author"),
            repo=commit.get("repo"),
        )

        if commit.get("repo"):

            store.add_relation(
                cid,
                "BELONGS_TO",
                _slug(commit["repo"], "repo"),
            )

    for pr in sources.get("pull_requests", []):

        title = pr.get("title", "pr")

        pid = _slug(title, "pr")

        store.add_entity(
            pid,
            "PR",
            title,
            state=pr.get("state"),
            repo=pr.get("repo"),
        )

    for contributor in sources.get("contributors", []):

        name = contributor.get("name", "dev")

        did = _slug(name, "developer")

        store.add_entity(
            did,
            "Developer",
            name,
            source="github",
        )

    for task in sources.get("tasks", []):

        title = task.get("title", "task")

        tid = _slug(title, "task")

        store.add_entity(
            tid,
            "Task",
            title,
            assignee=task.get("assignee"),
            sprint_state=task.get("sprint_state"),
        )

        store.add_relation(
            tid,
            "PART_OF",
            sprint_id,
        )

        if task.get("assignee"):

            aid = _slug(
                str(task["assignee"]).split(",")[0].strip(),
                "developer",
            )

            if aid not in store.entities:

                store.add_entity(
                    aid,
                    "Developer",
                    str(task["assignee"]).split(",")[0].strip(),
                    source="plane",
                )

            store.add_relation(
                aid,
                "ASSIGNED_TO",
                tid,
            )

            store.add_relation(
                aid,
                "WORKS_ON",
                tid,
            )

    for alert in sources.get("alerts", []):

        label = alert.get("message") or alert.get("type", "risk")

        rid = _slug(label, "risk")

        store.add_entity(
            rid,
            "Risk",
            label,
            alert_type=alert.get("type"),
            task=alert.get("task"),
        )

        if alert.get("task"):

            store.add_relation(
                _slug(alert["task"], "task"),
                "BLOCKED_BY",
                rid,
            )

    for entry in sources.get("memory_history", []):

        msg = entry.get("message", "")[:60]

        if not msg:

            continue

        iid = _slug(msg, "issue")

        store.add_entity(
            iid,
            "Issue",
            msg,
            intent=entry.get("intent"),
        )

        store.add_relation(
            iid,
            "LINKED_TO",
            sprint_id,
        )

    return list(store.entities.values())
