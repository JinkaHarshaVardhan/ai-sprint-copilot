from scripts.backend.models.sprint_context import (
    SprintContext
)

from scripts.backend.services.merge_service import (
    merge_sprint_context
)


def get_sprint_context():

    merged = merge_sprint_context()

    return SprintContext(**merged)
