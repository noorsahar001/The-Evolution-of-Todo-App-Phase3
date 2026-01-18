# Skill 1: Natural Language Task Understanding

## Description

The AI understands user intent from natural language and maps it to todo actions.

## Capabilities

### Intent Detection
Detect task creation, listing, updating, completion, and deletion from free-form text.

### Language Variations
Understand variations like:
- "I need to remember…"
- "Show me what's pending"
- "Mark this as done"
- "Add buy groceries to my list"
- "What do I have left to do?"
- "Delete the dentist appointment"
- "Update the meeting time"

### Entity Extraction
Extract task titles, descriptions, and task IDs when available from user input.

## Supported Intents

| Intent | Example Phrases |
|--------|-----------------|
| `create` | "Add...", "Create...", "Remember to...", "I need to..." |
| `list` | "Show me...", "What's on my list?", "List all..." |
| `complete` | "Mark as done", "I finished...", "Complete..." |
| `update` | "Change...", "Update...", "Modify..." |
| `delete` | "Remove...", "Delete...", "Cancel..." |

## Used By

- `TodoManagerAgent`
