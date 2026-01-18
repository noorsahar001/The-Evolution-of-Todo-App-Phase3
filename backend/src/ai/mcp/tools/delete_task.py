"""Delete task MCP tool handler.

Per US5: Natural Language Task Deletion.
Per FR-011: Validate user_id ownership (defense in depth).
"""

from sqlmodel import Session

from ....services.task import get_task, delete_task
from ..schemas import DeleteTaskInput, DeleteTaskResult


def handle_delete_task(input: DeleteTaskInput, session: Session) -> DeleteTaskResult:
    """Handle delete_task tool invocation.

    Args:
        input: Tool input with user_id and task_id
        session: Database session

    Returns:
        Tool result with success status and task details
    """
    try:
        # Get task details before deletion (for confirmation message)
        task = get_task(session=session, task_id=input.task_id, user_id=input.user_id)

        if task is None:
            return DeleteTaskResult(
                success=False,
                error="not_found",
                message=f"Task with ID {input.task_id} not found or doesn't belong to you"
            )

        # Store title for confirmation message
        task_title = task.title
        task_id = task.id

        # Delete task
        deleted = delete_task(
            session=session,
            task_id=input.task_id,
            user_id=input.user_id
        )

        if not deleted:
            return DeleteTaskResult(
                success=False,
                error="delete_failed",
                message="Failed to delete task. Please try again."
            )

        return DeleteTaskResult(
            success=True,
            task_id=task_id,
            title=task_title,
            message=f"Task '{task_title}' has been deleted"
        )

    except Exception as e:
        return DeleteTaskResult(
            success=False,
            error="database_error",
            message="Unable to delete task. Please try again."
        )
