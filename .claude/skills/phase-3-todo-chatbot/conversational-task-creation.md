# Skill 2: Conversational Task Creation

## Description

The AI can create new tasks via conversation.

## Capabilities

### Natural Language Conversion
Convert natural language into structured task data.

### MCP Tool Integration
Call MCP tool `add_task` to persist tasks to the backend.

### Optional Fields Handling
Handle optional descriptions when provided by the user.

### User Confirmation
Confirm task creation politely with relevant details.

## Workflow

1. Parse user input to extract task title and optional description
2. Structure the data for the `add_task` MCP tool
3. Execute the tool call to create the task
4. Return a friendly confirmation message to the user

## Example Interactions

| User Input | Extracted Data | Response |
|------------|----------------|----------|
| "Add buy groceries" | `{ title: "buy groceries" }` | "I've added 'buy groceries' to your list." |
| "Remember to call mom - it's her birthday" | `{ title: "call mom", description: "it's her birthday" }` | "Task 'call mom' has been added with your note." |

## Used By

- `AddTaskSubAgent`
