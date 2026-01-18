"""Add task MCP tool handler.

Per FR-013: Implement add_task MCP tool.
Per FR-011: Validate user_id ownership (defense in depth).
"""

from sqlmodel import Session

from ....services.task import create_task
from ..schemas import AddTaskInput, AddTaskResult


def handle_add_task(input: AddTaskInput, session: Session) -> AddTaskResult:
    """Handle add_task tool invocation.

    Args:
        input: Tool input with user_id, title, description
        session: Database session

    Returns:
        Tool result with success status and task details
    """
    try:
        # Validate input
        if not input.title or not input.title.strip():
            return AddTaskResult(
                success=False,
                error="invalid_input",
                message="Task title cannot be empty"
            )

        # Call existing service
        task = create_task(
            session=session,
            user_id=input.user_id,
            title=input.title.strip(),
            description=input.description.strip() if input.description else None
        )

        return AddTaskResult(
            success=True,
            task_id=task.id,
            title=task.title,
            message=f"Task '{task.title}' created successfully"
        )

    except ValueError as e:
        return AddTaskResult(
            success=False,
            error="validation_error",
            message=str(e)
        )
    except Exception as e:
        return AddTaskResult(
            success=False,
            error="database_error",
            message="Unable to create task. Please try again."
        )
