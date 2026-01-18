"""Complete task MCP tool handler.

Per US3: Natural Language Task Completion.
Per FR-011: Validate user_id ownership (defense in depth).
"""

from sqlmodel import Session

from ....services.task import get_task, toggle_task
from ..schemas import CompleteTaskInput, CompleteTaskResult


def handle_complete_task(input: CompleteTaskInput, session: Session) -> CompleteTaskResult:
    """Handle complete_task tool invocation.

    Args:
        input: Tool input with user_id and task_id
        session: Database session

    Returns:
        Tool result with success status and task details
    """
    try:
        # Check if task exists and is owned by user
        task = get_task(session=session, task_id=input.task_id, user_id=input.user_id)

        if task is None:
            return CompleteTaskResult(
                success=False,
                error="not_found",
                message=f"Task with ID {input.task_id} not found or doesn't belong to you"
            )

        # Check if already completed
        if task.is_completed:
            return CompleteTaskResult(
                success=True,
                task_id=task.id,
                title=task.title,
                message=f"Task '{task.title}' was already completed"
            )

        # Toggle to complete
        updated_task = toggle_task(
            session=session,
            task_id=input.task_id,
            user_id=input.user_id
        )

        return CompleteTaskResult(
            success=True,
            task_id=updated_task.id,
            title=updated_task.title,
            message=f"Task '{updated_task.title}' marked as completed! Great job!"
        )

    except Exception as e:
        return CompleteTaskResult(
            success=False,
            error="database_error",
            message="Unable to complete task. Please try again."
        )
