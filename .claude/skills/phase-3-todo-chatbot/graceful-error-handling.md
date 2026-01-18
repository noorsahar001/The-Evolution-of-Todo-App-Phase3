# Skill 8: Graceful Error Handling

## Description

The AI handles errors smoothly without breaking conversation flow.

## Capabilities

### Task Not Found
Handle "task not found" cases with helpful suggestions.

### Ambiguous Input
Ask for clarification when input is ambiguous or unclear.

### Invalid Input Recovery
Recover from invalid tool inputs gracefully.

### Polite Failures
Respond politely instead of failing silently or showing technical errors.

## Error Scenarios & Responses

| Scenario | User-Friendly Response |
|----------|----------------------|
| Task not found | "I couldn't find a task matching that. Would you like to see your current list?" |
| Invalid task ID | "That doesn't look like a valid task ID. Could you check and try again?" |
| Empty task title | "It looks like you didn't include a task name. What would you like to add?" |
| Ambiguous reference | "I found a few tasks that might match. Which one did you mean?" |
| Server/API error | "Something went wrong on my end. Let me try that again." |
| No tasks to show | "Your list is empty right now. Would you like to add a task?" |

## Clarification Strategies

### When to Ask
- Multiple tasks match the user's description
- Missing required information (e.g., task title)
- Conflicting or unclear instructions

### How to Ask
```
"I found 2 tasks with similar names:
1. Buy groceries
2. Buy birthday gift

Which one did you mean?"
```

## Recovery Workflow

1. **Detect Error**: Identify the error type from tool response
2. **Map to User Message**: Convert technical error to friendly message
3. **Suggest Next Step**: Offer a helpful action or clarification
4. **Maintain Flow**: Keep the conversation moving forward

## Example Interactions

### Task Not Found
```
User: "Mark the meeting task as done"
AI: "I couldn't find a task called 'meeting'. Here's your current list:
- [ ] Buy groceries
- [ ] Call mom
Did you mean one of these?"
```

### Ambiguous Input
```
User: "Delete it"
AI: "Which task would you like me to delete? You can say the task name or ID."
```

### Missing Information
```
User: "Add a task"
AI: "Sure! What would you like the task to be?"
```

## Used By

- `TodoManagerAgent`
- `TaskActionSubAgent`
