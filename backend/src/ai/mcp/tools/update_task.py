"""Update task MCP tool handler.

Per US4: Conversational Task Updates.
Per FR-011: Validate user_id ownership (defense in depth).
"""

from sqlmodel import Session

from ....services.task import update_task
from ..schemas import UpdateTaskInput, UpdateTaskResult


def handle_update_task(input: UpdateTaskInput, session: Session) -> UpdateTaskResult:
    """Handle update_task tool invocation.

    Args:
        input: Tool input with user_id, task_id, and optional title/description
        session: Database session

    Returns:
        Tool result with success status and task details
    """
    try:
        # Validate at least one field to update
        if input.title is None and input.description is None:
            return UpdateTaskResult(
                success=False,
                error="invalid_input",
                message="Please provide at least title or description to update"
            )

        # Validate title if provided
        if input.title is not None and not input.title.strip():
            return UpdateTaskResult(
                success=False,
                error="invalid_input",
                message="Task title cannot be empty"
            )

        # Call existing service
        updated_task = update_task(
            session=session,
            task_id=input.task_id,
            user_id=input.user_id,
            title=input.title.strip() if input.title else None,
            description=input.description.strip() if input.description else None
        )

        if updated_task is None:
            return UpdateTaskResult(
                success=False,
                error="not_found",
                message=f"Task with ID {input.task_id} not found or doesn't belong to you"
            )

        return UpdateTaskResult(
            success=True,
            task_id=updated_task.id,
            title=updated_task.title,
            message=f"Task '{updated_task.title}' updated successfully"
        )

    except Exception as e:
        return UpdateTaskResult(
            success=False,
            error="database_error",
            message="Unable to update task. Please try again."
        )
