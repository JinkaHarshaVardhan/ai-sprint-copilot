from pydantic import BaseModel
from typing import Any, List


class SprintContext(BaseModel):

    developers: List[Any]

    activity: List[Any]

    tasks: List[Any]

    pull_requests: List[Any]
