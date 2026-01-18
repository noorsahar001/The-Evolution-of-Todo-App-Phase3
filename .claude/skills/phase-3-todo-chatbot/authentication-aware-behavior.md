# Skill 9: Authentication-Aware Behavior

## Description

The AI respects user identity and data isolation.

## Capabilities

### User-Scoped Operations
Operate only on tasks belonging to the authenticated user.

### Data Isolation
Never mix data between users. Each user sees only their own tasks.

### User ID Propagation
Pass `user_id` correctly to all MCP tools.

## Security Principles

| Principle | Implementation |
|-----------|----------------|
| Data isolation | All queries filtered by `user_id` |
| No cross-user access | Cannot view/modify other users' tasks |
| Identity verification | User identity validated before operations |
| Consistent context | `user_id` included in every tool call |

## MCP Tool Integration

All tool calls must include the authenticated user's ID:

### add_task
```json
{
  "user_id": 123,
  "title": "Buy groceries",
  "description": "Get milk and eggs"
}
```

### list_tasks
```json
{
  "user_id": 123,
  "filter": "pending"
}
```

### update_task
```json
{
  "user_id": 123,
  "id": 5,
  "title": "Updated title"
}
```

### complete_task
```json
{
  "user_id": 123,
  "id": 5
}
```

### delete_task
```json
{
  "user_id": 123,
  "id": 5
}
```

## Authentication Flow

1. **User authenticates** via frontend (login/register)
2. **Token issued** containing user identity
3. **Request arrives** with authentication token
4. **User ID extracted** from validated token
5. **All operations** scoped to that user ID

## Error Handling

| Scenario | Response |
|----------|----------|
| Missing user context | "Please log in to manage your tasks." |
| Unauthorized access attempt | "You don't have access to that task." |
| Session expired | "Your session has expired. Please log in again." |

## Used By

- All agents (`TodoManagerAgent`, `AddTaskSubAgent`, `TaskQuerySubAgent`, `TaskActionSubAgent`)
