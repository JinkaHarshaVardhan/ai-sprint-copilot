from typing import Dict, List, Optional

from a2a.core.task import TaskState, TaskStatus


class TaskManager:

    def __init__(self):

        self._tasks: Dict[str, TaskState] = {}

    def create(
        self,
        agent_id: str,
        context_id: str,
        message_id: Optional[str] = None,
    ) -> TaskState:

        task = TaskState(
            agent_id=agent_id,
            context_id=context_id,
            message_id=message_id,
            status=TaskStatus.WORKING,
        )

        self._tasks[task.task_id] = task

        return task

    def get(self, task_id: str) -> Optional[TaskState]:

        return self._tasks.get(task_id)

    def update_status(
        self,
        task_id: str,
        status: TaskStatus,
        artifact_id: Optional[str] = None,
        error: Optional[str] = None,
    ) -> TaskState:

        task = self._tasks[task_id]

        task.touch(status)

        if artifact_id:

            task.artifact_id = artifact_id

        if error:

            task.error = error

        return task

    def list_tasks(self) -> List[TaskState]:

        return list(self._tasks.values())

    def clear(self):

        self._tasks = {}


_task_manager: Optional[TaskManager] = None


def get_task_manager() -> TaskManager:

    global _task_manager

    if _task_manager is None:

        _task_manager = TaskManager()

    return _task_manager


def reset_task_manager():

    global _task_manager

    _task_manager = None
