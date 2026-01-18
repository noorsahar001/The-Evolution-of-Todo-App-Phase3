# Research Document: AI Chatbot Integration

**Feature**: 001-ai-chatbot
**Date**: 2026-01-13
**Purpose**: Resolve technical unknowns and establish architectural decisions for Phase 3

## Research Areas

### 1. MCP (Model Context Protocol) SDK Integration

**Research Question**: How to implement MCP server and tools in Python FastAPI environment?

**Decision**: Use official MCP Python SDK with FastAPI integration pattern

**Rationale**:
- Official MCP SDK provides standardized tool definition and execution patterns
- Native Python support ensures compatibility with existing FastAPI backend
- Tool execution lifecycle (registration, invocation, response handling) is well-defined
- Supports structured input/output schemas via Pydantic models

**Implementation Pattern**:
```python
from mcp import MCPServer, Tool, ToolResult
from pydantic import BaseModel

# Tool schema definition
class AddTaskInput(BaseModel):
    user_id: int
    title: str
    description: str | None = None

# Tool implementation
@server.tool("add_task")
async def add_task(input: AddTaskInput) -> ToolResult:
    # Call existing task service
    task = create_task(session, input.user_id, input.title, input.description)
    return ToolResult(success=True, data=task.dict())
```

**Alternatives Considered**:
- Custom tool protocol: Rejected due to lack of standardization and interoperability
- LangChain tools: Rejected to avoid heavyweight dependency and maintain Cohere-specific integration
- Direct function calling: Rejected due to lack of structured tool metadata and discovery

**References**:
- MCP SDK Documentation: Model Context Protocol specification
- FastAPI async patterns for database session management
- Existing task service functions in `backend/src/services/task.py`

---

### 2. Cohere API Integration for Agent Execution

**Research Question**: How to adapt OpenAI Agents SDK patterns to use Cohere API instead of OpenAI/Gemini models?

**Decision**: Use Cohere Python SDK with custom agent orchestration layer following OpenAI Agents SDK patterns

**Rationale**:
- Cohere API supports tool/function calling via `tools` parameter in chat completion
- Agent patterns (routing, delegation, tool execution) are implementation-agnostic
- Cohere provides chat completion streaming and structured responses
- No need for full OpenAI Agents SDK dependency - implement pattern concepts directly

**Implementation Architecture**:
```python
from cohere import Client

class BaseAgent:
    def __init__(self, cohere_client: Client, system_prompt: str):
        self.client = cohere_client
        self.system_prompt = system_prompt
        self.tools = []  # MCP tools registered with agent

    async def run(self, message: str, history: list[dict]) -> dict:
        # 1. Build chat history with system prompt
        # 2. Call Cohere chat completion with tools
        # 3. Handle tool calls if present
        # 4. Return final response
        pass
```

**Agent Hierarchy**:
- **TodoManagerAgent**: Uses Cohere to determine intent, delegates to sub-agents
- **TaskQueryAgent**: Invokes `list_tasks` tool based on filter intent
- **TaskActionAgent**: Routes to `update_task`, `complete_task`, or `delete_task` tools
- **AddTaskSubAgent**: Extracts task details and invokes `add_task` tool

**Cohere-Specific Features**:
- `tools` parameter for function calling definitions
- `tool_results` parameter for multi-turn tool execution
- `preamble` for system instructions
- `chat_history` for conversation context

**Alternatives Considered**:
- OpenAI API with Agents SDK: Rejected per constitutional requirement (Cohere only)
- Gemini API: Explicitly rejected per constitutional requirement
- LangChain agents: Rejected to avoid abstraction overhead and maintain direct Cohere control

**References**:
- Cohere API Documentation: Chat API with tool use
- OpenAI Agents SDK patterns: Agent, Runner, Tool abstractions
- Existing auth flow in `backend/src/services/auth.py`

---

### 3. Stateless Conversation Storage

**Research Question**: How to persist and reconstruct conversation history efficiently for stateless operation?

**Decision**: Store conversation messages in PostgreSQL with conversation_id grouping, load last N messages per request

**Rationale**:
- Existing Neon PostgreSQL database supports JSONB for metadata storage
- SQLModel ORM simplifies conversation/message model creation
- Conversation history reconstruction is straightforward with ordered queries
- Limiting loaded messages (e.g., last 50) prevents unbounded context growth

**Database Schema**:
```python
class Conversation(SQLModel, table=True):
    id: int (PK)
    user_id: int (FK to User, indexed)
    created_at: datetime
    updated_at: datetime

class Message(SQLModel, table=True):
    id: int (PK)
    conversation_id: int (FK to Conversation, indexed)
    role: str  # "user" or "assistant"
    content: str (TEXT)
    metadata: dict | None (JSONB for tool calls)
    created_at: datetime (indexed)
```

**History Loading Strategy**:
```python
def load_conversation_history(
    session: Session,
    conversation_id: int,
    user_id: int,
    limit: int = 50
) -> list[Message]:
    # Load last N messages ordered by created_at DESC, then reverse
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = session.exec(statement).all()
    return list(reversed(messages))  # Return chronological order
```

**Alternatives Considered**:
- Redis for conversation cache: Rejected to avoid additional dependency and maintain single database source of truth
- In-memory session storage: Rejected per constitutional stateless requirement
- Full conversation history loading: Deferred - implement with limit, add pagination if performance issues arise

**Performance Considerations**:
- Index on (conversation_id, created_at) for efficient message retrieval
- Index on (user_id) for conversation lookup
- JSONB index on metadata if tool call querying needed (future optimization)

---

### 4. ChatKit Frontend Integration

**Research Question**: How to integrate OpenAI ChatKit UI components with custom FastAPI backend?

**Decision**: Use ChatKit React components with custom API adapter layer

**Rationale**:
- ChatKit provides pre-built chat UI components (message list, input, bubbles)
- Components are framework-agnostic and work with Next.js
- Custom adapter transforms FastAPI responses to ChatKit expected format
- Maintains native look/feel through Tailwind CSS customization

**Integration Pattern**:
```typescript
// Custom API adapter
class TodoChatAdapter {
  private apiUrl: string;
  private userId: string;
  private conversationId: string | null = null;

  async sendMessage(message: string): Promise<ChatKitMessage> {
    const response = await fetch(`${this.apiUrl}/api/${this.userId}/chat`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${getJwtToken()}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        conversation_id: this.conversationId,
        message: message
      })
    });

    const data = await response.json();
    this.conversationId = data.conversation_id;

    // Transform to ChatKit format
    return {
      id: data.message_id,
      role: 'assistant',
      content: data.response,
      timestamp: data.timestamp
    };
  }
}
```

**ChatKit Component Usage**:
```tsx
import { ChatContainer, MessageList, MessageInput } from '@chatkit/react';

function ChatbotWidget() {
  const adapter = new TodoChatAdapter(apiUrl, userId);

  return (
    <ChatContainer>
      <MessageList messages={messages} />
      <MessageInput onSend={(msg) => adapter.sendMessage(msg)} />
    </ChatContainer>
  );
}
```

**Alternatives Considered**:
- Custom chat UI from scratch: Rejected to reduce implementation time and leverage proven components
- Headless chat library: Considered but ChatKit provides better visual starting point
- Direct OpenAI API integration: N/A - using custom backend per requirements

**UI Integration Points**:
- Chatbot icon in dashboard header/sidebar
- Modal or slide-over panel for chat interface
- Tailwind CSS styling to match existing app theme
- Persistent conversation ID in localStorage or session storage

---

### 5. Error Handling and User Experience Patterns

**Research Question**: How to implement graceful error handling that maintains conversation flow?

**Decision**: Multi-layer error handling with user-friendly message translation

**Error Handling Layers**:

1. **MCP Tool Layer**:
```python
@server.tool("add_task")
async def add_task(input: AddTaskInput) -> ToolResult:
    try:
        task = create_task(session, input.user_id, input.title, input.description)
        return ToolResult(
            success=True,
            data={"task_id": task.id, "title": task.title}
        )
    except ValidationError as e:
        return ToolResult(
            success=False,
            error="invalid_input",
            message="Task title cannot be empty"
        )
    except DatabaseError as e:
        return ToolResult(
            success=False,
            error="database_error",
            message="Unable to save task"
        )
```

2. **Agent Layer**:
```python
async def run(self, message: str, history: list[dict]) -> dict:
    try:
        response = await self.client.chat(
            message=message,
            chat_history=history,
            tools=self.tools,
            preamble=self.system_prompt
        )

        # Handle tool calls
        if response.tool_calls:
            tool_results = await self.execute_tools(response.tool_calls)
            # Retry with tool results
            final_response = await self.client.chat(
                message=message,
                chat_history=history,
                tools=self.tools,
                tool_results=tool_results
            )
            return final_response

        return response

    except CohereAPIError as e:
        # Return friendly fallback message
        return {
            "text": "I'm having trouble processing your request right now. Please try again in a moment.",
            "error": True
        }
```

3. **API Endpoint Layer**:
```python
@router.post("/api/{user_id}/chat")
async def chat(
    user_id: int,
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    # Validate user_id matches JWT
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    try:
        # Run agent
        response = await agent.run(request.message, conversation_history)

        # Store message
        store_message(session, conversation_id, "assistant", response.text)

        return ChatResponse(
            conversation_id=conversation_id,
            response=response.text,
            timestamp=datetime.now()
        )

    except Exception as e:
        logger.error(f"Chat error for user {user_id}: {e}")
        return ChatResponse(
            conversation_id=conversation_id,
            response="I encountered an error. Please try again.",
            error=True
        )
```

**User-Friendly Message Patterns**:
| Error Type | User Message |
|------------|--------------|
| Task not found | "I couldn't find that task. Would you like to see your current tasks?" |
| Ambiguous input | "I'm not sure what you mean. Could you rephrase that?" |
| Tool failure | "Something went wrong while processing your request. Please try again." |
| API timeout | "I'm having trouble connecting right now. Please try again in a moment." |
| Invalid input | "I need more information. What would you like to add to your list?" |

**Rationale**:
- Errors never crash conversation - always return valid response
- Technical details hidden from users per constitutional requirement
- Conversation state preserved even during errors
- Logging captures technical details for debugging without exposing to user

---

### 6. Agent Delegation and Intent Detection

**Research Question**: How does TodoManagerAgent determine which sub-agent to delegate to?

**Decision**: Use Cohere's natural language understanding with system prompt guidance and few-shot examples

**Implementation Pattern**:

```python
class TodoManagerAgent(BaseAgent):
    def __init__(self, cohere_client: Client):
        system_prompt = """You are a todo list assistant router.
        Your job is to understand the user's intent and delegate to the appropriate agent:

        - TaskQueryAgent: For listing, showing, or viewing tasks (e.g., "show my tasks", "what's pending?")
        - TaskActionAgent: For completing, updating, or deleting tasks (e.g., "mark X as done", "delete task 3")
        - AddTaskSubAgent: For creating new tasks (e.g., "add", "create", "remember")

        Always ask for clarification if intent is unclear.
        Never perform actions directly - always delegate to sub-agents.
        """
        super().__init__(cohere_client, system_prompt)

        self.sub_agents = {
            "query": TaskQueryAgent(cohere_client),
            "action": TaskActionAgent(cohere_client),
            "add": AddTaskSubAgent(cohere_client)
        }

    async def run(self, message: str, history: list[dict]) -> dict:
        # Use Cohere to classify intent
        intent_response = await self.client.chat(
            message=f"Classify this user message into one of [query, action, add, unclear]: {message}",
            preamble=self.system_prompt
        )

        intent = self.extract_intent(intent_response.text)

        if intent == "unclear":
            return {
                "text": "I'm not sure what you'd like to do. You can ask me to:\n- Add a new task\n- Show your tasks\n- Complete, update, or delete tasks",
                "needs_clarification": True
            }

        # Delegate to appropriate sub-agent
        sub_agent = self.sub_agents[intent]
        return await sub_agent.run(message, history)
```

**Alternatives Considered**:
- Keyword matching: Rejected as too brittle for natural language variability
- LLM-based intent classifier: This IS the chosen approach using Cohere
- All agents with all tools: Rejected to maintain clear separation of concerns and reduce prompt complexity

**Rationale**:
- Cohere's NLU handles natural language variability better than rule-based systems
- System prompts guide intent detection with clear agent responsibilities
- Explicit delegation maintains architectural clarity and testability
- Fallback to clarification prevents incorrect assumptions

---

## Summary of Architectural Decisions

### Technology Stack (Confirmed)

| Component | Technology | Rationale |
|-----------|------------|-----------|
| Backend Framework | FastAPI (existing) | Already in use, async support, OpenAPI docs |
| Database | Neon PostgreSQL (existing) | Already in use, SQLModel ORM |
| LLM Provider | Cohere API | Constitutional requirement |
| Tool Protocol | MCP SDK (Python) | Standard protocol, official SDK |
| Agent Pattern | Custom (OpenAI concepts) | Cohere-compatible implementation |
| Frontend Chat UI | OpenAI ChatKit | Pre-built components, customizable |
| Authentication | JWT (existing) | Already in use, stateless |

### Architecture Principles (Validated)

1. **Stateless Execution**: All conversation state in database, no in-memory sessions
2. **Tool-First Design**: Agents invoke MCP tools exclusively, never direct DB access
3. **Single Source of Truth**: Reuse existing Task table, auth system, and service layer
4. **User Isolation**: JWT validation at API layer, user_id enforcement at tool layer
5. **Graceful Degradation**: Errors return user-friendly messages, maintain conversation flow

### Integration Points (Identified)

| Integration | Existing System | New System |
|-------------|-----------------|------------|
| Task Operations | `backend/src/services/task.py` | MCP tool implementations |
| Authentication | `backend/src/api/deps.py::get_current_user` | Chat API endpoint |
| Database Models | `backend/src/models/` | New Conversation, Message models |
| Frontend Dashboard | `frontend/src/app/dashboard/` | Chatbot icon + modal |
| Environment Config | `backend/src/core/config.py` | COHERE_API_KEY variable |

### Implementation Sequence (Phase Order)

1. **Phase A**: Review existing backend, confirm reusable components
2. **Phase B**: Implement MCP server and 5 tools (add, list, update, complete, delete)
3. **Phase C**: Implement 4 agents with Cohere integration
4. **Phase D**: Create `/api/{user_id}/chat` endpoint with conversation persistence
5. **Phase E**: Integrate ChatKit UI into frontend dashboard
6. **Phase F**: Add error handling and UX polish
7. **Phase G**: End-to-end testing and validation

---

## Open Questions / Future Considerations

1. **Conversation Pruning**: How/when to archive old conversations (deferred to future phase with monitoring)
2. **Multi-Language Support**: Currently English-only, internationalization deferred
3. **Streaming Responses**: Cohere supports streaming, but Phase 3 uses synchronous completion
4. **Rate Limiting**: Per-user rate limits on chat endpoint (infrastructure concern, not feature implementation)
5. **Analytics**: Task completion analytics via chatbot (explicitly out of scope for Phase 3)

---

**Research Completed**: 2026-01-13
**Next Phase**: Create data-model.md and API contracts
