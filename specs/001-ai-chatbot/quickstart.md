# Quickstart Guide: AI Chatbot Integration

**Feature**: 001-ai-chatbot
**Date**: 2026-01-13
**Audience**: Developers implementing Phase 3
**Prerequisites**: Phase 2 Todo Web Application completed and running

## Overview

This guide walks through implementing the AI-powered chatbot for todo management, from setup to deployment.

**Implementation Time Estimate**: The implementation follows a phased approach:
- Phase A (Preparation): Environment setup and review
- Phase B (MCP Server): Tool implementation
- Phase C (Agents): AI agent system
- Phase D (Chat API): Backend endpoint
- Phase E (Frontend): UI integration
- Phase F (Polish): Error handling
- Phase G (Testing): Validation

## Prerequisites

### Environment Requirements

- Python 3.11+ (existing backend)
- Node.js 18+ with npm (existing frontend)
- PostgreSQL database (Neon Serverless, already configured)
- Git (for version control)

### Required API Keys

1. **Cohere API Key** ([cohere.com](https://cohere.com))
   - Sign up for Cohere account
   - Generate API key from dashboard
   - Add to `.env` file: `COHERE_API_KEY=your_key_here`

### Python Dependencies (Add to requirements.txt)

```txt
# Existing dependencies (already present)
fastapi>=0.104.0
sqlmodel>=0.0.14
pydantic>=2.0.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
psycopg2-binary>=2.9.9

# New Phase 3 dependencies
cohere>=4.0.0           # Cohere Python SDK for LLM
mcp-sdk>=1.0.0          # Model Context Protocol SDK (check official package name)
```

### Frontend Dependencies (Add to package.json)

```json
{
  "dependencies": {
    "next": "14.0.0",
    "react": "18.2.0",
    "typescript": "5.2.2",
    "@openai/chatkit": "^1.0.0"  // ChatKit UI components
  }
}
```

---

## Phase A: Preparation & Alignment

### Step 1: Review Existing Backend Structure

```bash
# Check existing models
ls -la backend/src/models/
# Expected: user.py, task.py

# Check existing services
ls -la backend/src/services/
# Expected: auth.py, task.py

# Check existing API routes
ls -la backend/src/api/routes/
# Expected: auth.py, tasks.py
```

### Step 2: Create New Directory Structure

```bash
# Create AI module directories
mkdir -p backend/src/ai/agents
mkdir -p backend/src/ai/mcp/tools
mkdir -p backend/src/ai/llm

# Create new model files
touch backend/src/models/conversation.py
touch backend/src/models/message.py

# Create new service files
touch backend/src/services/conversation.py
touch backend/src/services/message.py

# Create new API route
touch backend/src/api/routes/chat.py
```

### Step 3: Environment Configuration

Add to `backend/.env`:

```env
# Existing variables
DATABASE_URL=postgresql://...
JWT_SECRET=...

# Phase 3 additions
COHERE_API_KEY=your_cohere_api_key_here
COHERE_MODEL=command-r-plus  # Or latest Cohere model
MAX_CONVERSATION_HISTORY=50   # Limit messages loaded per request
```

Update `backend/src/core/config.py`:

```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Existing settings
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"

    # Phase 3 additions
    cohere_api_key: str
    cohere_model: str = "command-r-plus"
    max_conversation_history: int = 50

    class Config:
        env_file = ".env"
```

---

## Phase B: MCP Server Implementation

### Step 1: Define Tool Schemas

Create `backend/src/ai/mcp/schemas.py`:

```python
from pydantic import BaseModel, Field

class AddTaskInput(BaseModel):
    user_id: int
    title: str = Field(min_length=1, max_length=200)
    description: str | None = None

class AddTaskResult(BaseModel):
    success: bool
    task_id: int | None = None
    title: str | None = None
    error: str | None = None
    message: str | None = None

# Define similar schemas for list_tasks, update_task, complete_task, delete_task
# See contracts/mcp-tools.md for full schemas
```

### Step 2: Implement MCP Tools

Create `backend/src/ai/mcp/tools/add_task.py`:

```python
from sqlmodel import Session
from ...services.task import create_task
from ..schemas import AddTaskInput, AddTaskResult

async def handle_add_task(input: AddTaskInput, session: Session) -> AddTaskResult:
    """Handle add_task tool invocation.

    Per FR-013: Implement add_task MCP tool.
    """
    try:
        # Validate input
        if not input.title.strip():
            return AddTaskResult(
                success=False,
                error="invalid_input",
                message="Task title cannot be empty"
            )

        # Call existing service
        task = create_task(
            session=session,
            user_id=input.user_id,
            title=input.title,
            description=input.description
        )

        return AddTaskResult(
            success=True,
            task_id=task.id,
            title=task.title,
            message=f"Task '{task.title}' created successfully"
        )

    except Exception as e:
        return AddTaskResult(
            success=False,
            error="database_error",
            message="Unable to create task, please try again"
        )
```

Implement similar handlers for other tools (list_tasks, update_task, complete_task, delete_task) in separate files.

### Step 3: Create MCP Server

Create `backend/src/ai/mcp/server.py`:

```python
from mcp import MCPServer
from .schemas import *
from .tools.add_task import handle_add_task
from .tools.list_tasks import handle_list_tasks
from .tools.update_task import handle_update_task
from .tools.complete_task import handle_complete_task
from .tools.delete_task import handle_delete_task

def create_mcp_server() -> MCPServer:
    """Create and configure MCP server with all tools.

    Per FR-012: Agents operate exclusively through MCP tools.
    """
    server = MCPServer(name="todo-task-server")

    # Register tools
    server.register_tool(
        name="add_task",
        description="Create a new task for the user",
        input_schema=AddTaskInput,
        handler=handle_add_task
    )

    server.register_tool(
        name="list_tasks",
        description="List tasks with optional filter (all/pending/completed)",
        input_schema=ListTasksInput,
        handler=handle_list_tasks
    )

    # Register other tools...

    return server
```

---

## Phase C: Agent System Setup

### Step 1: Create Cohere Client Wrapper

Create `backend/src/ai/llm/client.py`:

```python
import cohere
from ...core.config import settings

class CohereClient:
    """Wrapper for Cohere API client.

    Per FR-025: Use Cohere API exclusively for language generation.
    """

    def __init__(self):
        self.client = cohere.Client(api_key=settings.cohere_api_key)
        self.model = settings.cohere_model

    async def chat(
        self,
        message: str,
        chat_history: list[dict],
        tools: list[dict] | None = None,
        preamble: str | None = None
    ) -> dict:
        """Send chat completion request to Cohere.

        Args:
            message: User's current message
            chat_history: Previous messages [{role, message}]
            tools: MCP tool definitions for function calling
            preamble: System instructions

        Returns:
            Cohere chat response with text and optional tool_calls
        """
        response = self.client.chat(
            message=message,
            chat_history=chat_history,
            tools=tools,
            preamble=preamble,
            model=self.model
        )
        return response
```

### Step 2: Implement Base Agent

Create `backend/src/ai/agents/base.py`:

```python
from abc import ABC, abstractmethod
from ..llm.client import CohereClient

class BaseAgent(ABC):
    """Base class for all AI agents.

    Per FR-011: All agents MUST be stateless.
    """

    def __init__(self, cohere_client: CohereClient, system_prompt: str):
        self.client = cohere_client
        self.system_prompt = system_prompt
        self.tools = []

    @abstractmethod
    async def run(self, message: str, history: list[dict]) -> dict:
        """Execute agent logic.

        Args:
            message: User's message
            history: Conversation history

        Returns:
            Agent response with text and metadata
        """
        pass
```

### Step 3: Implement Specialized Agents

Create `backend/src/ai/agents/task_query.py`:

```python
from .base import BaseAgent
from ..llm.client import CohereClient

class TaskQueryAgent(BaseAgent):
    """Agent for querying and listing tasks.

    Per FR-008: Handles task listing with filters.
    """

    def __init__(self, cohere_client: CohereClient):
        system_prompt = """You are a task query assistant.
        Your job is to help users view their tasks.
        Use the list_tasks tool to retrieve tasks.
        Support filters: all, pending, completed.
        Present results in a friendly, readable format.
        """
        super().__init__(cohere_client, system_prompt)

        # Register tool schemas
        self.tools = [
            {
                "name": "list_tasks",
                "description": "List user's tasks with optional filter",
                "parameter_definitions": {
                    "user_id": {"type": "int", "required": True},
                    "filter": {
                        "type": "str",
                        "required": False,
                        "description": "Filter: 'all', 'pending', or 'completed'"
                    }
                }
            }
        ]

    async def run(self, message: str, history: list[dict]) -> dict:
        # Call Cohere with list_tasks tool
        # Handle tool execution
        # Return formatted response
        pass
```

Implement similar agents for `TodoManagerAgent`, `TaskActionAgent`, and `AddTaskSubAgent`. See research.md for agent hierarchy and delegation patterns.

---

## Phase D: Chat API Endpoint

### Step 1: Create Conversation/Message Models

Create `backend/src/models/conversation.py`:

```python
from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel

class Conversation(SQLModel, table=True):
    __tablename__ = "conversation"

    id: Optional[int] = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="user.id", nullable=False, index=True)
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
```

Create similar model for `Message` in `backend/src/models/message.py` (see data-model.md for schema).

### Step 2: Create Database Migration

```bash
# Generate migration
alembic revision --autogenerate -m "Add conversation and message tables"

# Review migration file in alembic/versions/
# Ensure indexes and foreign keys are correct

# Apply migration
alembic upgrade head
```

### Step 3: Implement Chat Service

Create `backend/src/services/conversation.py`:

```python
from sqlmodel import Session, select
from ..models.conversation import Conversation
from ..models.message import Message

def load_conversation_history(
    session: Session,
    conversation_id: int,
    user_id: int,
    limit: int = 50
) -> list[Message]:
    """Load recent messages for stateless agent execution.

    Per FR-005: Reconstruct conversation history from database.
    """
    # Verify ownership
    conv = session.get(Conversation, conversation_id)
    if not conv or conv.user_id != user_id:
        return []

    # Load messages
    statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = session.exec(statement).all()
    return list(reversed(messages))  # Chronological order

# Implement create_conversation, store_message, etc.
```

### Step 4: Create Chat API Endpoint

Create `backend/src/api/routes/chat.py`:

```python
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session
from pydantic import BaseModel

from ...api.deps import get_current_user, get_db
from ...models.user import User
from ...services.conversation import (
    load_conversation_history,
    create_conversation,
    store_message
)
from ...ai.agents.todo_manager import TodoManagerAgent
from ...ai.llm.client import CohereClient

router = APIRouter()

class ChatRequest(BaseModel):
    conversation_id: int | None = None
    message: str

class ChatResponse(BaseModel):
    conversation_id: int
    message_id: int
    response: str
    timestamp: str

@router.post("/api/{user_id}/chat", response_model=ChatResponse)
async def chat(
    user_id: int,
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_db)
):
    """AI chatbot endpoint for natural language todo management.

    Per FR-001, FR-002, FR-003: JWT-authenticated chat with user_id validation.
    """
    # Validate user_id matches JWT
    if user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Forbidden")

    # Get or create conversation
    if request.conversation_id:
        history = load_conversation_history(
            session, request.conversation_id, user_id
        )
        conversation_id = request.conversation_id
    else:
        conversation = create_conversation(session, user_id)
        conversation_id = conversation.id
        history = []

    # Store user message
    store_message(session, conversation_id, "user", request.message)

    # Run agent
    cohere_client = CohereClient()
    agent = TodoManagerAgent(cohere_client)
    response = await agent.run(request.message, history)

    # Store assistant message
    message = store_message(
        session,
        conversation_id,
        "assistant",
        response["text"],
        metadata=response.get("metadata")
    )

    return ChatResponse(
        conversation_id=conversation_id,
        message_id=message.id,
        response=response["text"],
        timestamp=message.created_at.isoformat()
    )
```

Register route in `backend/src/main.py`:

```python
from .api.routes import chat

app.include_router(chat.router, tags=["chat"])
```

---

## Phase E: Frontend Chatbot Integration

### Step 1: Install ChatKit

```bash
cd frontend
npm install @openai/chatkit
```

### Step 2: Create Chat API Client

Create `frontend/src/lib/chat-api.ts`:

```typescript
interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

interface ChatRequest {
  conversation_id?: number;
  message: string;
}

interface ChatResponse {
  conversation_id: number;
  message_id: number;
  response: string;
  timestamp: string;
}

export class ChatAPI {
  private baseUrl: string;
  private userId: string;
  private conversationId: number | null = null;

  constructor(baseUrl: string, userId: string) {
    this.baseUrl = baseUrl;
    this.userId = userId;
  }

  async sendMessage(message: string): Promise<ChatMessage> {
    const token = localStorage.getItem('access_token');

    const response = await fetch(
      `${this.baseUrl}/api/${this.userId}/chat`,
      {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          conversation_id: this.conversationId,
          message
        } as ChatRequest)
      }
    );

    if (!response.ok) {
      throw new Error(`Chat API error: ${response.statusText}`);
    }

    const data: ChatResponse = await response.json();
    this.conversationId = data.conversation_id;

    return {
      role: 'assistant',
      content: data.response,
      timestamp: data.timestamp
    };
  }
}
```

### Step 3: Create Chatbot Component

Create `frontend/src/components/chat/ChatbotWidget.tsx`:

```typescript
'use client';

import { useState } from 'react';
import { ChatContainer, MessageList, MessageInput } from '@chatkit/react';
import { ChatAPI } from '@/lib/chat-api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export function ChatbotWidget({ userId }: { userId: string }) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isOpen, setIsOpen] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  const chatApi = new ChatAPI(process.env.NEXT_PUBLIC_API_URL!, userId);

  const handleSend = async (message: string) => {
    // Add user message
    const userMsg: Message = {
      id: Date.now().toString(),
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, userMsg]);
    setIsLoading(true);

    try {
      // Get assistant response
      const assistantMsg = await chatApi.sendMessage(message);
      setMessages(prev => [...prev, {
        id: (Date.now() + 1).toString(),
        ...assistantMsg
      }]);
    } catch (error) {
      console.error('Chat error:', error);
      // Show error message
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <>
      {/* Chatbot Icon */}
      <button
        onClick={() => setIsOpen(true)}
        className="fixed bottom-4 right-4 bg-blue-500 text-white p-4 rounded-full shadow-lg hover:bg-blue-600"
      >
        💬
      </button>

      {/* Chat Modal */}
      {isOpen && (
        <div className="fixed bottom-20 right-4 w-96 h-[600px] bg-white shadow-2xl rounded-lg flex flex-col">
          <div className="flex justify-between items-center p-4 border-b">
            <h3 className="font-semibold">Todo Assistant</h3>
            <button onClick={() => setIsOpen(false)}>✕</button>
          </div>

          <ChatContainer className="flex-1">
            <MessageList messages={messages} />
            {isLoading && <div className="p-2 text-gray-500">Thinking...</div>}
          </ChatContainer>

          <MessageInput onSend={handleSend} placeholder="Ask me anything about your tasks..." />
        </div>
      )}
    </>
  );
}
```

### Step 4: Integrate into Dashboard

Update `frontend/src/app/dashboard/layout.tsx`:

```typescript
import { ChatbotWidget } from '@/components/chat/ChatbotWidget';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const userId = getUserIdFromSession(); // Get from auth context

  return (
    <div>
      {children}
      <ChatbotWidget userId={userId} />
    </div>
  );
}
```

---

## Phase F: Error Handling & UX Polish

### Backend Error Handling

Update chat endpoint with comprehensive error handling:

```python
@router.post("/api/{user_id}/chat")
async def chat(...):
    try:
        # ... agent execution
    except CohereAPIError as e:
        logger.error(f"Cohere API error: {e}")
        return ChatResponse(
            conversation_id=conversation_id,
            message_id=0,
            response="I'm having trouble processing your request. Please try again in a moment.",
            timestamp=datetime.now().isoformat()
        )
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return ChatResponse(
            conversation_id=conversation_id,
            message_id=0,
            response="An error occurred. Please try again.",
            timestamp=datetime.now().isoformat()
        )
```

### Frontend Error Handling

Add error states to chat component:

```typescript
const handleSend = async (message: string) => {
  try {
    // ... send message
  } catch (error) {
    setMessages(prev => [...prev, {
      id: Date.now().toString(),
      role: 'assistant',
      content: 'Sorry, I encountered an error. Please try again.',
      timestamp: new Date().toISOString()
    }]);
  }
};
```

---

## Phase G: Testing & Validation

### Backend Tests

Create `backend/tests/test_chat_api.py`:

```python
import pytest
from fastapi.testclient import TestClient

def test_chat_endpoint_creates_conversation(client: TestClient, auth_headers):
    response = client.post(
        "/api/1/chat",
        json={"message": "Add buy groceries"},
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "conversation_id" in data
    assert "response" in data

def test_chat_endpoint_continues_conversation(client: TestClient, auth_headers):
    # First message
    response1 = client.post(
        "/api/1/chat",
        json={"message": "Add buy groceries"},
        headers=auth_headers
    )
    conv_id = response1.json()["conversation_id"]

    # Second message
    response2 = client.post(
        "/api/1/chat",
        json={"conversation_id": conv_id, "message": "Show my tasks"},
        headers=auth_headers
    )
    assert response2.status_code == 200
    assert response2.json()["conversation_id"] == conv_id

# Add more tests for tool execution, error handling, etc.
```

### Manual Testing Checklist

- [ ] **Task Creation**: "Add buy groceries to my list"
- [ ] **Task Listing**: "Show my tasks", "What's pending?"
- [ ] **Task Completion**: "Mark task 1 as done", "I finished shopping"
- [ ] **Task Updates**: "Change task 2 to buy vegetables"
- [ ] **Task Deletion**: "Delete task 3", "Remove X from my list"
- [ ] **Conversation Persistence**: Refresh page, verify history loads
- [ ] **Error Handling**: Invalid task ID, empty input, API failures
- [ ] **User Isolation**: User cannot access other users' tasks
- [ ] **Authentication**: Expired JWT redirects to login

---

## Deployment Checklist

- [ ] Add `COHERE_API_KEY` to production environment variables
- [ ] Run database migrations (`alembic upgrade head`)
- [ ] Install new Python dependencies
- [ ] Install new frontend dependencies
- [ ] Build frontend (`npm run build`)
- [ ] Test API endpoints in staging
- [ ] Monitor Cohere API usage and rate limits
- [ ] Set up logging for chat interactions
- [ ] Configure error tracking (Sentry, etc.)

---

## Troubleshooting

### Common Issues

**Issue**: "Cohere API key not found"
- **Solution**: Check `.env` file has `COHERE_API_KEY` set
- **Verify**: `echo $COHERE_API_KEY` in terminal

**Issue**: "conversation_id not found"
- **Solution**: Ensure database migration ran successfully
- **Verify**: Check tables exist: `\dt conversation` in psql

**Issue**: "ChatKit components not rendering"
- **Solution**: Check ChatKit installation and imports
- **Verify**: `npm list @openai/chatkit`

**Issue**: "Tool calls not working"
- **Solution**: Verify MCP server registration and tool schemas
- **Debug**: Add logging to tool handlers

---

## Next Steps

After completing Phase 3 implementation:

1. **Monitor Usage**: Track conversation volume and Cohere API costs
2. **Gather Feedback**: User testing to refine natural language patterns
3. **Optimize Performance**: Database query optimization, conversation history limits
4. **Phase 4/5 Planning**: Multi-conversation management, advanced features

---

**Quickstart Guide Completed**: 2026-01-13
**Questions?**: Refer to spec.md, research.md, data-model.md, and contracts/
