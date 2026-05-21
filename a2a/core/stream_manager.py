from typing import Any, Dict, List, Optional

from a2a.core.events import A2AEvent, EventType


class StreamManager:

    def __init__(self):

        self._events: List[A2AEvent] = []

        self._flow: List[str] = []

        self._langgraph_trace: List[str] = []

        self._langchain_trace: List[str] = []

    def emit(self, event: A2AEvent) -> A2AEvent:

        self._events.append(event)

        return event

    def add_flow(self, edge: str):

        if edge not in self._flow:

            self._flow.append(edge)

    def add_langgraph(self, node: str):

        self._langgraph_trace.append(node)

    def add_langchain(self, step: str):

        self._langchain_trace.append(step)

    def logs(self) -> List[Dict[str, Any]]:

        return [event.to_dict() for event in self._events]

    def log_lines(self) -> List[str]:

        return [event.to_log_line() for event in self._events]

    def active_flow(self) -> List[str]:

        return list(self._flow)

    def observability(self) -> Dict[str, Any]:

        return {
            "logs": self.logs(),
            "flow": self.active_flow(),
            "langgraph_trace": list(self._langgraph_trace),
            "langchain_trace": list(self._langchain_trace),
        }

    def clear(self):

        self._events = []

        self._flow = []

        self._langgraph_trace = []

        self._langchain_trace = []


_stream_manager: Optional[StreamManager] = None


def get_stream_manager() -> StreamManager:

    global _stream_manager

    if _stream_manager is None:

        _stream_manager = StreamManager()

    return _stream_manager


def reset_stream_manager():

    global _stream_manager

    _stream_manager = None
