# MCP Tool Contracts

**Feature**: 001-ai-chatbot
**Date**: 2026-01-13
**Purpose**: Define MCP (Model Context Protocol) tool schemas for AI agent task operations

## Overview

MCP tools provide the interface between AI agents and the task management system. All tools follow a consistent pattern:

1. Accept structured input (validated by Pydantic)
2. Call existing task service functions
3. Return structured result (success/failure + data/error)

**Constitutional Requirements**:
- FR-012: Agents operate exclusively through MCP tools (no direct DB access)
- FR-018: All tools validate user_id ownership before operations
- FR-019: All tools return structured success/failure responses

## Tool Schema Format

Each tool follows this structure:

```python
class ToolInput(BaseModel):
    """Input parameters for tool"""
    user_id: int
    # ... other fields

class ToolResult(BaseModel):
    """Tool execution result"""
    success: bool
    data: dict | None = None
    error: str | None = None
    message: str | None = None
```

---

## Tool 1: add_task

**Purpose**: Create a new task for the authenticated user
**Spec Reference**: FR-013, US1 (Natural Language Task Creation)
**Service Function**: `backend/src/services/task.py::create_task`

### Input Schema

```python
from pydantic import BaseModel, Field

class AddTaskInput(BaseModel):
    """Input for add_task tool.

    Per FR-013: System MUST implement add_task tool.
    Per US1: Extract title (required) and description (optional).
    """

    user_id: int = Field(
        description="Authenticated user ID from JWT (server-provided, not agent-generated)"
    )
    title: str = Field(
        min_length=1,
        max_length=200,
        description="Task title (required, non-empty)"
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="Task description (optional)"
    )
```

### Output Schema

```python
class AddTaskResult(BaseModel):
    """Result from add_task tool."""

    success: bool = Field(description="True if task created successfully")
    task_id: int | None = Field(default=None, description="ID of created task")
    title: str | None = Field(default=None, description="Task title (confirmation)")
    error: str | None = Field(
        default=None,
        description="Error code if failed: 'invalid_input', 'database_error'"
    )
    message: str | None = Field(
        default=None,
        description="User-friendly message"
    )
```

### Examples

**Success Case**:
```json
{
  "input": {
    "user_id": 1,
    "title": "buy groceries",
    "description": "milk, eggs, bread"
  },
  "result": {
    "success": true,
    "task_id": 15,
    "title": "buy groceries",
    "error": null,
    "message": "Task 'buy groceries' created successfully"
  }
}
```

**Error Case (Empty Title)**:
```json
{
  "input": {
    "user_id": 1,
    "title": "",
    "description": null
  },
  "result": {
    "success": false,
    "task_id": null,
    "title": null,
    "error": "invalid_input",
    "message": "Task title cannot be empty"
  }
}
```

---

## Tool 2: list_tasks

**Purpose**: Retrieve tasks for authenticated user with optional filtering
**Spec Reference**: FR-014, US2 (Conversational Task Querying)
**Service Function**: `backend/src/services/task.py::list_tasks`

### Input Schema

```python
class ListTasksInput(BaseModel):
    """Input for list_tasks tool.

    Per FR-014: System MUST implement list_tasks with filter support.
    Per US2: Support 'all', 'pending', 'completed' filters.
    """

    user_id: int = Field(description="Authenticated user ID from JWT")
    filter: str | None = Field(
        default="all",
        description="Task filter: 'all', 'pending', or 'completed'"
    )
```

### Output Schema

```python
class TaskSummary(BaseModel):
    """Summary of a single task."""
    id: int
    title: str
    description: str | None
    is_completed: bool
    created_at: str  # ISO 8601

class ListTasksResult(BaseModel):
    """Result from list_tasks tool."""

    success: bool = Field(description="True if query successful")
    tasks: list[TaskSummary] | None = Field(
        default=None,
        description="List of tasks matching filter"
    )
    count: int | None = Field(default=None, description="Number of tasks returned")
    filter_applied: str | None = Field(
        default=None,
        description="Filter that was applied"
    )
    error: str | None = Field(
        default=None,
        description="Error code if failed: 'invalid_filter'"
    )
    message: str | None = Field(default=None, description="User-friendly message")
```

### Examples

**Success Case (Pending Tasks)**:
```json
{
  "input": {
    "user_id": 1,
    "filter": "pending"
  },
  "result": {
    "success": true,
    "tasks": [
      {
        "id": 15,
        "title": "buy groceries",
        "description": "milk, eggs, bread",
        "is_completed": false,
        "created_at": "2026-01-13T10:00:00Z"
      },
      {
        "id": 16,
        "title": "call dentist",
        "description": null,
        "is_completed": false,
        "created_at": "2026-01-13T09:00:00Z"
      }
    ],
    "count": 2,
    "filter_applied": "pending",
    "error": null,
    "message": "Found 2 pending tasks"
  }
}
```

**Success Case (Empty List)**:
```json
{
  "input": {
    "user_id": 1,
    "filter": "all"
  },
  "result": {
    "success": true,
    "tasks": [],
    "count": 0,
    "filter_applied": "all",
    "error": null,
    "message": "Your task list is empty"
  }
}
```

---

## Tool 3: update_task

**Purpose**: Modify title and/or description of existing task
**Spec Reference**: FR-015, US4 (Conversational Task Updates)
**Service Function**: `backend/src/services/task.py::update_task`

### Input Schema

```python
class UpdateTaskInput(BaseModel):
    """Input for update_task tool.

    Per FR-015: System MUST implement update_task tool.
    Per US4: Support updating title and/or description.
    """

    user_id: int = Field(description="Authenticated user ID from JWT")
    task_id: int = Field(description="ID of task to update")
    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200,
        description="New title (optional, but must be non-empty if provided)"
    )
    description: str | None = Field(
        default=None,
        max_length=2000,
        description="New description (optional, null to clear)"
    )
```

### Output Schema

```python
class UpdateTaskResult(BaseModel):
    """Result from update_task tool."""

    success: bool = Field(description="True if task updated successfully")
    task_id: int | None = Field(default=None, description="ID of updated task")
    title: str | None = Field(default=None, description="Updated title")
    description: str | None = Field(default=None, description="Updated description")
    error: str | None = Field(
        default=None,
        description="Error code: 'not_found', 'unauthorized', 'invalid_input'"
    )
    message: str | None = Field(default=None, description="User-friendly message")
```

### Examples

**Success Case (Update Title)**:
```json
{
  "input": {
    "user_id": 1,
    "task_id": 15,
    "title": "buy vegetables",
    "description": null
  },
  "result": {
    "success": true,
    "task_id": 15,
    "title": "buy vegetables",
    "description": "milk, eggs, bread",
    "error": null,
    "message": "Task 15 updated successfully"
  }
}
```

**Error Case (Task Not Found)**:
```json
{
  "input": {
    "user_id": 1,
    "task_id": 999,
    "title": "new title",
    "description": null
  },
  "result": {
    "success": false,
    "task_id": null,
    "title": null,
    "description": null,
    "error": "not_found",
    "message": "Task not found or you don't have permission to update it"
  }
}
```

---

## Tool 4: complete_task

**Purpose**: Mark task as completed
**Spec Reference**: FR-016, US3 (Natural Language Task Completion)
**Service Function**: `backend/src/services/task.py::toggle_task` (set to completed)

### Input Schema

```python
class CompleteTaskInput(BaseModel):
    """Input for complete_task tool.

    Per FR-016: System MUST implement complete_task tool.
    Per US3: Mark tasks as complete via natural language.
    """

    user_id: int = Field(description="Authenticated user ID from JWT")
    task_id: int = Field(description="ID of task to mark as complete")
```

### Output Schema

```python
class CompleteTaskResult(BaseModel):
    """Result from complete_task tool."""

    success: bool = Field(description="True if task marked complete")
    task_id: int | None = Field(default=None, description="ID of completed task")
    title: str | None = Field(default=None, description="Task title (confirmation)")
    is_completed: bool | None = Field(
        default=None,
        description="Completion status after operation"
    )
    error: str | None = Field(
        default=None,
        description="Error code: 'not_found', 'unauthorized'"
    )
    message: str | None = Field(default=None, description="User-friendly message")
```

### Examples

**Success Case**:
```json
{
  "input": {
    "user_id": 1,
    "task_id": 15
  },
  "result": {
    "success": true,
    "task_id": 15,
    "title": "buy groceries",
    "is_completed": true,
    "error": null,
    "message": "Task 'buy groceries' marked as complete"
  }
}
```

**Error Case (Already Completed)**:
```json
{
  "input": {
    "user_id": 1,
    "task_id": 14
  },
  "result": {
    "success": true,
    "task_id": 14,
    "title": "submit report",
    "is_completed": true,
    "error": null,
    "message": "Task 'submit report' was already complete"
  }
}
```

---

## Tool 5: delete_task

**Purpose**: Permanently delete task
**Spec Reference**: FR-017, US5 (Natural Language Task Deletion)
**Service Function**: `backend/src/services/task.py::delete_task`

### Input Schema

```python
class DeleteTaskInput(BaseModel):
    """Input for delete_task tool.

    Per FR-017: System MUST implement delete_task tool.
    Per US5: Delete tasks via natural language commands.
    """

    user_id: int = Field(description="Authenticated user ID from JWT")
    task_id: int = Field(description="ID of task to delete")
```

### Output Schema

```python
class DeleteTaskResult(BaseModel):
    """Result from delete_task tool."""

    success: bool = Field(description="True if task deleted successfully")
    task_id: int | None = Field(default=None, description="ID of deleted task")
    title: str | None = Field(
        default=None,
        description="Title of deleted task (confirmation)"
    )
    error: str | None = Field(
        default=None,
        description="Error code: 'not_found', 'unauthorized'"
    )
    message: str | None = Field(default=None, description="User-friendly message")
```

### Examples

**Success Case**:
```json
{
  "input": {
    "user_id": 1,
    "task_id": 15
  },
  "result": {
    "success": true,
    "task_id": 15,
    "title": "buy groceries",
    "error": null,
    "message": "Task 'buy groceries' deleted successfully"
  }
}
```

**Error Case (Not Found)**:
```json
{
  "input": {
    "user_id": 1,
    "task_id": 999
  },
  "result": {
    "success": false,
    "task_id": null,
    "title": null,
    "error": "not_found",
    "message": "Task not found or you don't have permission to delete it"
  }
}
```

---

## Tool Registration Pattern

All tools must be registered with the MCP server:

```python
from mcp import MCPServer

server = MCPServer(name="todo-task-server")

# Register all tools
server.register_tool(
    name="add_task",
    description="Create a new task for the user",
    input_schema=AddTaskInput,
    handler=handle_add_task
)

server.register_tool(
    name="list_tasks",
    description="List tasks with optional filter (all/pending/completed)",
    input_schema=ListTasksInput,
    handler=handle_list_tasks
)

server.register_tool(
    name="update_task",
    description="Update task title and/or description",
    input_schema=UpdateTaskInput,
    handler=handle_update_task
)

server.register_tool(
    name="complete_task",
    description="Mark task as completed",
    input_schema=CompleteTaskInput,
    handler=handle_complete_task
)

server.register_tool(
    name="delete_task",
    description="Delete task permanently",
    input_schema=DeleteTaskInput,
    handler=handle_delete_task
)
```

---

## Error Handling Standards

All tools follow consistent error handling:

### Error Codes

| Code | Meaning | User Message Pattern |
|------|---------|---------------------|
| `invalid_input` | Validation failed | "Task title cannot be empty" |
| `not_found` | Task doesn't exist or wrong user | "Task not found or you don't have permission" |
| `unauthorized` | User doesn't own task | "You don't have permission to modify this task" |
| `database_error` | DB operation failed | "Unable to complete operation, please try again" |
| `invalid_filter` | Unknown filter value | "Invalid filter. Use 'all', 'pending', or 'completed'" |

### Error Response Pattern

```python
return ToolResult(
    success=False,
    error="error_code",
    message="User-friendly explanation"
)
```

---

## Security Validation

All tools MUST enforce user ownership before operations:

```python
async def handle_update_task(input: UpdateTaskInput) -> UpdateTaskResult:
    # Get task with user_id validation
    task = get_task(session, input.task_id, input.user_id)

    if task is None:
        # Don't reveal if task exists for other user - return same error
        return UpdateTaskResult(
            success=False,
            error="not_found",
            message="Task not found or you don't have permission to update it"
        )

    # Proceed with update...
```

**Security Principle**: Never reveal whether task exists if user doesn't own it. Use same "not found" message for both cases.

---

## Tool Invocation Lifecycle

1. **Agent Request**: Agent determines which tool to call based on user intent
2. **Input Validation**: Pydantic validates input schema
3. **User Ownership Check**: Tool verifies user_id matches task owner
4. **Service Call**: Tool invokes existing task service function
5. **Result Packaging**: Tool wraps service result in structured response
6. **Agent Processing**: Agent receives result and generates natural language response

---

## Testing Considerations

Each tool should have integration tests covering:

- ✅ Success case with valid input
- ✅ Task not found error
- ✅ User doesn't own task (unauthorized)
- ✅ Validation error (empty title, invalid filter, etc.)
- ✅ Database error handling
- ✅ Edge cases (already completed task, empty list, etc.)

---

**MCP Tool Contracts Completed**: 2026-01-13
**Next Phase**: Create quickstart guide and complete plan.md
