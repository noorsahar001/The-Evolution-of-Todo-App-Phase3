"""List tasks MCP tool handler.

Per FR-008: Handles task listing with filters.
Per FR-011: Validate user_id ownership (defense in depth).
"""

from sqlmodel import Session

from ....services.task import list_tasks
from ..schemas import ListTasksInput, ListTasksResult, TaskInfo


def handle_list_tasks(input: ListTasksInput, session: Session) -> ListTasksResult:
    """Handle list_tasks tool invocation.

    Args:
        input: Tool input with user_id and filter
        session: Database session

    Returns:
        Tool result with success status and task list
    """
    try:
        # Validate filter
        valid_filters = ["all", "pending", "completed"]
        filter_value = input.filter.lower() if input.filter else "all"

        if filter_value not in valid_filters:
            return ListTasksResult(
                success=False,
                error="invalid_filter",
                message=f"Invalid filter '{filter_value}'. Use: all, pending, or completed"
            )

        # Get all tasks for user
        tasks = list_tasks(session=session, user_id=input.user_id)

        # Apply filter
        if filter_value == "pending":
            filtered_tasks = [t for t in tasks if not t.is_completed]
        elif filter_value == "completed":
            filtered_tasks = [t for t in tasks if t.is_completed]
        else:  # "all"
            filtered_tasks = tasks

        # Convert to TaskInfo schema
        task_infos = [
            TaskInfo(
                id=task.id,
                title=task.title,
                description=task.description,
                is_completed=task.is_completed,
                created_at=task.created_at.isoformat()
            )
            for task in filtered_tasks
        ]

        # Generate message
        if not task_infos:
            if filter_value == "pending":
                message = "You have no pending tasks. Great job!"
            elif filter_value == "completed":
                message = "You haven't completed any tasks yet."
            else:
                message = "You have no tasks. Start by adding one!"
        else:
            message = f"Found {len(task_infos)} {filter_value} task(s)"

        return ListTasksResult(
            success=True,
            tasks=task_infos,
            count=len(task_infos),
            filter=filter_value,
            message=message
        )

    except Exception as e:
        return ListTasksResult(
            success=False,
            error="database_error",
            message="Unable to retrieve tasks. Please try again."
        )
