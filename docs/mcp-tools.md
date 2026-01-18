# MCP Tools Documentation

This document describes the Model Context Protocol (MCP) tools available in the AI chatbot system. These tools enable the AI agents to interact with the task management system.

## Overview

The MCP tools provide a structured interface between the AI agents and the task service layer. Each tool:
- Has defined input/output schemas
- Validates user ownership
- Returns consistent response formats
- Handles errors gracefully

## Available Tools

### add_task

Creates a new task for the user.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "title": {
      "type": "string",
      "description": "Task title (1-200 characters)",
      "minLength": 1,
      "maxLength": 200
    },
    "description": {
      "type": "string",
      "description": "Optional task description",
      "maxLength": 1000
    }
  },
  "required": ["title"]
}
```

**Output Schema:**
```json
{
  "success": true,
  "task": {
    "id": 1,
    "title": "Buy groceries",
    "description": "Milk, eggs, bread",
    "completed": false,
    "created_at": "2026-01-15T10:30:00Z"
  }
}
```

**Error Response:**
```json
{
  "success": false,
  "error": "Title cannot be empty",
  "error_type": "validation_error"
}
```

---

### list_tasks

Retrieves the user's tasks with optional filtering.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "filter": {
      "type": "string",
      "enum": ["all", "pending", "completed"],
      "default": "all",
      "description": "Filter tasks by completion status"
    },
    "limit": {
      "type": "integer",
      "minimum": 1,
      "maximum": 100,
      "default": 50,
      "description": "Maximum number of tasks to return"
    }
  }
}
```

**Output Schema:**
```json
{
  "success": true,
  "tasks": [
    {
      "id": 1,
      "title": "Buy groceries",
      "description": "Milk, eggs",
      "completed": false,
      "created_at": "2026-01-15T10:30:00Z"
    }
  ],
  "total": 5,
  "filter_applied": "pending"
}
```

---

### complete_task

Marks a task as completed.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "task_id": {
      "type": "integer",
      "description": "ID of the task to complete",
      "minimum": 1
    }
  },
  "required": ["task_id"]
}
```

**Output Schema:**
```json
{
  "success": true,
  "task": {
    "id": 1,
    "title": "Buy groceries",
    "completed": true,
    "completed_at": "2026-01-15T14:00:00Z"
  },
  "message": "Task completed successfully"
}
```

**Error Response (not found):**
```json
{
  "success": false,
  "error": "Task not found",
  "error_type": "not_found",
  "task_id": 999
}
```

---

### update_task

Updates a task's title and/or description.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "task_id": {
      "type": "integer",
      "description": "ID of the task to update",
      "minimum": 1
    },
    "title": {
      "type": "string",
      "description": "New title (optional)",
      "minLength": 1,
      "maxLength": 200
    },
    "description": {
      "type": "string",
      "description": "New description (optional)",
      "maxLength": 1000
    }
  },
  "required": ["task_id"]
}
```

**Output Schema:**
```json
{
  "success": true,
  "task": {
    "id": 1,
    "title": "Buy groceries and supplies",
    "description": "Updated description",
    "completed": false
  },
  "message": "Task updated successfully"
}
```

---

### delete_task

Permanently removes a task.

**Input Schema:**
```json
{
  "type": "object",
  "properties": {
    "task_id": {
      "type": "integer",
      "description": "ID of the task to delete",
      "minimum": 1
    }
  },
  "required": ["task_id"]
}
```

**Output Schema:**
```json
{
  "success": true,
  "deleted_task_id": 1,
  "message": "Task deleted successfully"
}
```

## Security

All tools enforce:

1. **User Ownership**: Operations only affect the authenticated user's tasks
2. **Input Validation**: All inputs are validated against schemas
3. **Error Isolation**: Errors don't expose system internals

## Error Types

| Error Type | Description |
|------------|-------------|
| `validation_error` | Input doesn't match schema |
| `not_found` | Task doesn't exist |
| `unauthorized` | User doesn't own the resource |
| `internal_error` | System error (logged for debugging) |

## Usage in Agents

Tools are invoked by agents through the MCP server:

```python
from backend.src.ai.mcp.server import execute_tool

result = execute_tool(
    tool_name="add_task",
    parameters={"title": "Buy groceries"},
    session=db_session,
    user_id=current_user_id
)
```

## Extending Tools

To add new tools:

1. Create schema in `backend/src/ai/mcp/schemas.py`
2. Create handler in `backend/src/ai/mcp/tools/`
3. Register in `backend/src/ai/mcp/server.py`
4. Update tool definitions list

Example handler structure:
```python
def handle_new_tool(
    parameters: dict,
    session: Session,
    user_id: int
) -> dict:
    """Handle new tool invocation."""
    # Validate input
    # Execute operation
    # Return result
```
