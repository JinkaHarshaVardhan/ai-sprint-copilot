from typing import Any, Dict, Optional
from uuid import uuid4

from a2a.agents.handlers import run_agent_handler
from a2a.core.artifact import Artifact
from a2a.core.context import A2AContext
from a2a.core.events import A2AEvent, EventType
from a2a.core.message import A2AMessage
from a2a.core.part import Part
from a2a.core.stream_manager import get_stream_manager
from a2a.core.task import TaskStatus
from a2a.core.task_manager import get_task_manager


class A2AClient:

    def send_message(
        self,
        agent_id: str,
        message: A2AMessage,
        context: Optional[A2AContext] = None,
        payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:

        stream = get_stream_manager()

        tasks = get_task_manager()

        ctx = context or A2AContext()

        message.message_id = message.message_id or str(uuid4())

        message.context_id = ctx.context_id

        task = tasks.create(
            agent_id=agent_id,
            context_id=ctx.context_id,
            message_id=message.message_id,
        )

        stream.emit(
            A2AEvent(
                event_type=EventType.SEND_MESSAGE,
                agent_id=agent_id,
                message=f"SendMessage to {agent_id}",
                task_id=task.task_id,
                context_id=ctx.context_id,
            )
        )

        stream.emit(
            A2AEvent(
                event_type=EventType.TASK_WORKING,
                agent_id=agent_id,
                status=TaskStatus.WORKING.value,
                task_id=task.task_id,
                context_id=ctx.context_id,
            )
        )

        request_payload = dict(payload or {})

        request_payload.setdefault(
            "message",
            message.text(),
        )

        try:

            result = run_agent_handler(
                agent_id,
                request_payload,
            )

            artifact = Artifact(
                task_id=task.task_id,
                agent_id=agent_id,
                parts=[
                    Part(
                        kind="data",
                        data=result,
                    )
                ],
            )

            tasks.update_status(
                task.task_id,
                TaskStatus.COMPLETED,
                artifact_id=artifact.artifact_id,
            )

            stream.emit(
                A2AEvent(
                    event_type=EventType.ARTIFACT_UPDATE,
                    agent_id=agent_id,
                    task_id=task.task_id,
                    context_id=ctx.context_id,
                    artifact_id=artifact.artifact_id,
                    status=TaskStatus.COMPLETED.value,
                )
            )

            stream.emit(
                A2AEvent(
                    event_type=EventType.TASK_COMPLETED,
                    agent_id=agent_id,
                    status=TaskStatus.COMPLETED.value,
                    task_id=task.task_id,
                    context_id=ctx.context_id,
                )
            )

            return {
                "task": task.to_dict(),
                "artifact": artifact.to_dict(),
                "result": result,
                "context": ctx.to_dict(),
            }

        except Exception as error:

            tasks.update_status(
                task.task_id,
                TaskStatus.FAILED,
                error=str(error),
            )

            stream.emit(
                A2AEvent(
                    event_type=EventType.TASK_FAILED,
                    agent_id=agent_id,
                    status=TaskStatus.FAILED.value,
                    task_id=task.task_id,
                    context_id=ctx.context_id,
                    message=str(error),
                )
            )

            raise
