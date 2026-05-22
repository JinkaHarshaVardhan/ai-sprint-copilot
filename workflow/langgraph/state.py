from typing import Any, Dict, List, TypedDict


class GraphState(TypedDict, total=False):

    message: str

    resolved_message: str

    intent: str

    history: List[Dict[str, Any]]

    context: str

    agent_output: Dict[str, Any]

    trace: List[Dict[str, Any]]

    response: str

    mode: str

    project_context: Dict[str, Any]
