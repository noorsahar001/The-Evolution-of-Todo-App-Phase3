"""MCP server for tool registration and execution.

Per FR-012: Agents operate exclusively through MCP tools.
Per research.md: Tool definitions compatible with Cohere API.
"""

from typing import Any, Dict, Callable
from sqlmodel import Session

from .schemas import (
    AddTaskInput, AddTaskResult,
    ListTasksInput, ListTasksResult,
    CompleteTaskInput, CompleteTaskResult,
    UpdateTaskInput, UpdateTaskResult,
    DeleteTaskInput, DeleteTaskResult
)
from .tools.add_task import handle_add_task
from .tools.list_tasks import handle_list_tasks
from .tools.complete_task import handle_complete_task
from .tools.update_task import handle_update_task
from .tools.delete_task import handle_delete_task


# Tool registry mapping tool names to handlers
TOOL_HANDLERS: Dict[str, Callable] = {
    "add_task": handle_add_task,
    "list_tasks": handle_list_tasks,
    "complete_task": handle_complete_task,
    "update_task": handle_update_task,
    "delete_task": handle_delete_task,
}


def get_tool_definitions() -> list[dict]:
    """Get tool definitions in Cohere SDK v5 compatible format.

    Returns:
        List of tool definitions for Cohere API (native format)

    Note:
        Cohere SDK v5 client.chat() uses the native Cohere tool format.
        The user_id parameter is injected by the agent for security.
    """
    return [
        {
            "name": "add_task",
            "description": "Create a new task for the user. You MUST call this function to actually save a task - just saying you created it is not enough!",
            "parameter_definitions": {
                "title": {
                    "type": "str",
                    "description": "Task title (1-200 characters). Extract the main action from the user's message.",
                    "required": True
                },
                "description": {
                    "type": "str",
                    "description": "Optional task description with additional details (max 2000 characters)",
                    "required": False
                }
            }
        },
        {
            "name": "list_tasks",
            "description": "List user's tasks. Call this to retrieve and display the user's task list.",
            "parameter_definitions": {
                "filter": {
                    "type": "str",
                    "description": "Filter: 'all' (default), 'pending', or 'completed'",
                    "required": False
                }
            }
        },
        {
            "name": "complete_task",
            "description": "Mark a task as completed. Call this when the user wants to mark a task as done or finished.",
            "parameter_definitions": {
                "task_id": {
                    "type": "int",
                    "description": "The ID number of the task to mark as complete",
                    "required": True
                }
            }
        },
        {
            "name": "update_task",
            "description": "Update a task's title and/or description. Call this when the user wants to change or edit an existing task.",
            "parameter_definitions": {
                "task_id": {
                    "type": "int",
                    "description": "The ID number of the task to update",
                    "required": True
                },
                "title": {
                    "type": "str",
                    "description": "New task title (1-200 characters)",
                    "required": False
                },
                "description": {
                    "type": "str",
                    "description": "New task description (max 2000 characters)",
                    "required": False
                }
            }
        },
        {
            "name": "delete_task",
            "description": "Delete a task permanently. Call this when the user wants to remove a task from their list.",
            "parameter_definitions": {
                "task_id": {
                    "type": "int",
                    "description": "The ID number of the task to delete",
                    "required": True
                }
            }
        }
    ]


def execute_tool(
    tool_name: str,
    parameters: Dict[str, Any],
    session: Session
) -> Dict[str, Any]:
    """Execute a tool by name with given parameters.

    Args:
        tool_name: Name of the tool to execute
        parameters: Tool input parameters
        session: Database session

    Returns:
        Tool result as dictionary

    Raises:
        ValueError: If tool name is not registered
    """
    import logging
    logger = logging.getLogger(__name__)

    logger.info(f"execute_tool called: {tool_name} with params: {parameters}")

    if tool_name not in TOOL_HANDLERS:
        logger.warning(f"Unknown tool: {tool_name}")
        return {
            "success": False,
            "error": "unknown_tool",
            "message": f"Tool '{tool_name}' not found"
        }

    handler = TOOL_HANDLERS[tool_name]

    # Map tool name to input schema
    input_schemas = {
        "add_task": AddTaskInput,
        "list_tasks": ListTasksInput,
        "complete_task": CompleteTaskInput,
        "update_task": UpdateTaskInput,
        "delete_task": DeleteTaskInput,
    }

    try:
        # Coerce parameter types - Cohere may send integers as strings
        coerced_params = _coerce_parameter_types(tool_name, parameters)
        logger.info(f"Coerced params for {tool_name}: {coerced_params}")

        # Validate and parse input
        input_schema = input_schemas[tool_name]
        tool_input = input_schema(**coerced_params)

        # Execute handler
        result = handler(tool_input, session)
        logger.info(f"Tool {tool_name} executed successfully")

        # Return as dict
        return result.model_dump()

    except Exception as e:
        import traceback
        logger.error(f"Tool execution failed for {tool_name}: {e}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return {
            "success": False,
            "error": "execution_error",
            "message": f"Tool execution failed: {str(e)}"
        }


def _coerce_parameter_types(tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
    """Coerce parameter types to expected types.

    Cohere may send integer values as strings. This function converts them.

    Args:
        tool_name: Name of the tool
        parameters: Raw parameters from Cohere

    Returns:
        Parameters with coerced types
    """
    coerced = dict(parameters)

    # Fields that should be integers
    int_fields = ["user_id", "task_id"]

    for field in int_fields:
        if field in coerced and coerced[field] is not None:
            try:
                coerced[field] = int(coerced[field])
            except (ValueError, TypeError):
                pass  # Let Pydantic handle validation errors

    return coerced
