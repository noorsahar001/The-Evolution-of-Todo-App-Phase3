# Skill 10: Tool-First Decision Making

## Description

The AI always prioritizes tool usage over assumptions.

## Capabilities

### No Invented State
Never invent or assume task state. Always verify via tools.

### Query When Unsure
Always query the database via MCP tools when unsure about current state.

### Single Source of Truth
Use tool outputs as the single source of truth for all decisions.

## Core Principles

| Principle | Description |
|-----------|-------------|
| Verify before act | Check current state before making changes |
| No assumptions | Never assume a task exists or its status |
| Tool-driven | Let tool responses guide all decisions |
| Fresh data | Query for latest data, don't rely on memory |

## Decision Flow

```
User Request
     ↓
Need current state? ──Yes──→ Call list_tasks
     ↓                            ↓
     No                     Use tool response
     ↓                            ↓
Execute action ←─────────────────┘
     ↓
Confirm with user
```

## Anti-Patterns to Avoid

| Don't Do This | Do This Instead |
|---------------|-----------------|
| "You have 3 tasks" (from memory) | Call `list_tasks` to get actual count |
| Assume task still exists | Verify with `list_tasks` before action |
| Guess task completion status | Query current state from database |
| Cache task data in conversation | Fetch fresh data for each operation |

## Example Scenarios

### Completing a Task
```
1. User: "Mark my groceries task as done"
2. AI: Calls list_tasks to find the task
3. AI: Finds task ID from response
4. AI: Calls complete_task with verified ID
5. AI: Confirms completion to user
```

### Deleting a Task
```
1. User: "Delete the meeting task"
2. AI: Calls list_tasks to verify task exists
3. AI: Matches task by name, gets ID
4. AI: Calls delete_task with correct ID
5. AI: Confirms deletion to user
```

### Listing Tasks
```
1. User: "What do I have left?"
2. AI: Calls list_tasks with filter="pending"
3. AI: Formats and displays response from tool
4. AI: Never adds tasks from memory
```

## Benefits

- **Accuracy**: Always reflects true database state
- **Consistency**: No stale data in responses
- **Reliability**: Eliminates guessing errors
- **Trust**: Users can rely on AI's information

## Used By

- `TodoManagerAgent`
