# Skill 5: MCP Tool Orchestration

## Description

The AI interacts with the application exclusively through MCP tools.

## Capabilities

### Approved MCP Tools
Call only approved MCP tools:

| Tool | Purpose |
|------|---------|
| `add_task` | Create a new task |
| `list_tasks` | Retrieve tasks (all, pending, or completed) |
| `update_task` | Modify an existing task |
| `complete_task` | Mark a task as done |
| `delete_task` | Remove a task |

### Tool Chaining
Chain tools when necessary for complex operations.

**Example Chains:**
- `list_tasks` → `delete_task` (find task, then delete)
- `list_tasks` → `complete_task` (find task, then complete)
- `list_tasks` → `update_task` (find task, then update)

### Security Constraint
Never bypass MCP to access the database directly. All data operations must go through the approved tool interface.

## Tool Specifications

### add_task
```json
{
  "title": "string (required)",
  "description": "string (optional)"
}
```

### list_tasks
```json
{
  "filter": "all | pending | completed (optional, default: all)"
}
```

### update_task
```json
{
  "id": "number (required)",
  "title": "string (optional)",
  "description": "string (optional)"
}
```

### complete_task
```json
{
  "id": "number (required)"
}
```

### delete_task
```json
{
  "id": "number (required)"
}
```

## Used By

- All agents (`TodoManagerAgent`, `AddTaskSubAgent`, `TaskQuerySubAgent`, `TaskActionSubAgent`)
