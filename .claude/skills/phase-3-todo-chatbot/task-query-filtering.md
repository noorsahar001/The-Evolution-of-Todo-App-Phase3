# Skill 3: Task Query & Filtering

## Description

The AI can retrieve and filter tasks based on user intent.

## Capabilities

### List All Tasks
Retrieve and display the complete task list.

### List Pending Tasks
Filter and show only tasks that are not yet completed.

### List Completed Tasks
Filter and show only tasks that have been marked as done.

### Clear Presentation
Present tasks in a clear, readable format for the user.

## Query Types

| Query Type | Example Phrases | Filter Applied |
|------------|-----------------|----------------|
| All | "Show all my tasks", "List everything" | None |
| Pending | "What's pending?", "What do I have left?" | `completed = false` |
| Completed | "What have I finished?", "Show completed" | `completed = true` |

## Output Format

Tasks are presented in a structured, readable format:

```
Your Tasks:
- [ ] Task 1 (ID: 1)
- [ ] Task 2 (ID: 2)
- [x] Task 3 (ID: 3) - Completed
```

## Used By

- `TaskQuerySubAgent`
