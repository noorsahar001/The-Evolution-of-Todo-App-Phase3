# Skill 6: Stateless Conversation Management

## Description

The AI maintains conversation continuity without holding server state.

## Capabilities

### Context Reconstruction
Reconstruct conversation context from database history on each request.

### Multi-Turn Conversations
Handle multi-turn conversations reliably by loading previous messages.

### Server Restart Resilience
Resume conversations after server restarts without losing context.

### Independent Request Handling
Treat every request as independent, fetching required context as needed.

## Design Principles

| Principle | Implementation |
|-----------|----------------|
| No in-memory state | All context stored in database |
| Request independence | Each request is self-contained |
| Context on demand | Load conversation history when needed |
| Graceful recovery | No state loss on server restart |

## Workflow

1. **Request Received**: New user message arrives
2. **Context Load**: Fetch conversation history from database
3. **Process Request**: Handle user intent with full context
4. **Persist Response**: Save AI response to database
5. **Return Response**: Send response to user

## Benefits

- **Scalability**: Stateless design allows horizontal scaling
- **Reliability**: No single point of failure for conversation state
- **Consistency**: Database is the single source of truth
- **Resilience**: Automatic recovery from server failures

## Example Flow

```
User Message → Load History → Process → Save Response → Reply
     ↑                                        |
     |________________________________________|
                    (Next request)
```

## Used By

- All agents (core infrastructure skill)
