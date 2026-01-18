# Skill 4: Task Action Execution

## Description

The AI can perform direct actions on existing tasks.

## Capabilities

### Complete a Task
Mark a task as done using the task ID or contextual reference.

### Update Task
Modify task title or description based on user request.

### Delete a Task
Remove a task from the list permanently.

### Task Resolution
Resolve task references by ID or context from conversation.

### Action Confirmation
Confirm actions after completion with clear feedback.

## Supported Actions

| Action | MCP Tool | Example Phrases |
|--------|----------|-----------------|
| Complete | `complete_task` | "Mark task 1 as done", "I finished the groceries" |
| Update | `update_task` | "Change task 2 to...", "Update the meeting time" |
| Delete | `delete_task` | "Remove task 3", "Delete the dentist appointment" |

## Task Resolution Methods

1. **By ID**: Direct reference like "task 1", "ID 3"
2. **By Title**: Fuzzy matching on task title like "the groceries task"
3. **By Context**: Using conversation context to infer which task

## Workflow

1. Parse user intent and identify the action type
2. Resolve the target task (by ID, title, or context)
3. Execute the appropriate MCP tool
4. Confirm the action with a friendly message

## Example Interactions

| User Input | Action | Response |
|------------|--------|----------|
| "Mark task 1 as complete" | `complete_task(1)` | "Task 1 has been marked as complete!" |
| "Delete the groceries task" | `delete_task(id)` | "I've removed 'buy groceries' from your list." |
| "Change task 2 to 'call dad'" | `update_task(2, title)` | "Task 2 has been updated to 'call dad'." |

## Used By

- `TaskActionSubAgent`
