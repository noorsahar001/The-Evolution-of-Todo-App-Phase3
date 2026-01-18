# Implementation Plan: AI-Powered Todo Chatbot

**Branch**: `001-ai-chatbot` | **Date**: 2026-01-13 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-ai-chatbot/spec.md`

## Summary

Phase 3 extends the existing Todo Web Application with an AI-powered conversational chatbot that enables natural language task management. The chatbot integrates seamlessly with the existing FastAPI backend and Next.js frontend, reusing all existing authentication, database models, and task service logic.

**Key Integration Points**:
- Reuses existing Task database table and service functions (no duplication)
- Extends backend with new Conversation/Message models and AI module
- Adds chat endpoint to existing FastAPI routes
- Integrates ChatKit UI component into existing Next.js dashboard
- Implements stateless agent system using Cohere API and MCP tools

**Constitutional Compliance**:
- Stateless architecture (FR-005): Server holds no in-memory state
- Tool-first design (FR-012): Agents use MCP tools exclusively
- Single source of truth (FR-033): Reuses existing Task table
- User isolation (FR-038, FR-039): JWT validation and user_id enforcement
- Cohere API exclusively (FR-025): No Gemini/OpenAI models

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5.2+ (frontend)
**Primary Dependencies**:
- Backend: FastAPI, SQLModel, Cohere SDK, MCP SDK
- Frontend: Next.js 14+, React 18, OpenAI ChatKit

**Storage**: Neon Serverless PostgreSQL (existing + 2 new tables: Conversation, Message)
**Testing**: pytest (backend), Jest + React Testing Library (frontend)
**Target Platform**: Web application (Linux server backend, browser frontend)
**Project Type**: Web (separate backend/ and frontend/ directories)

**Performance Goals**:
- Chat response time < 3 seconds under normal load (SC-005)
- Support 50+ consecutive messages without context loss (SC-010)
- Conversation history loading optimized with 50-message limit per request

**Constraints**:
- No Gemini or OpenAI models (constitutional requirement)
- No direct database access by agents (must use MCP tools)
- No modification of existing task/auth logic (only extend)
- Stateless architecture (no in-memory session state)

**Scale/Scope**:
- Phase 3 MVP: 6 prioritized user stories (P1: task creation/querying, P2: completion/persistence, P3: updates/deletion)
- 4 specialized agents (TodoManager, TaskQuery, TaskAction, AddTask)
- 5 MCP tools (add, list, update, complete, delete)
- 1 chat API endpoint
- 2 new database tables (Conversation, Message)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Phase 2 Compliance (Inherited)

✅ **User Authentication**: Existing JWT-based auth system reused
✅ **Task Isolation**: Existing user_id enforcement in task services
✅ **Stateless Backend**: Existing FastAPI setup is stateless
✅ **Database Persistence**: Existing Neon PostgreSQL + SQLModel ORM
✅ **No Hardcoded Secrets**: Existing `.env` configuration pattern

### Phase 3 Requirements (New)

✅ **Stateless Conversation Design** (Section XVII):
- Server MUST hold NO in-memory conversation state
- Conversation context reconstructed from database on every request
- All messages (user + assistant) persisted to database
- Implementation: Conversation/Message models with history loading service

✅ **Tool-First AI Design** (Section XVI):
- Agents MUST operate exclusively through MCP tools
- Agents MUST NEVER assume task state without calling tools
- Tool outputs are single source of truth
- Implementation: MCP server with 5 registered tools wrapping existing task services

✅ **Cohere API Exclusively** (Section XIV):
- LLM Provider: Cohere API only
- No Gemini or OpenAI models permitted
- Implementation: CohereClient wrapper, all agents use Cohere chat completion

✅ **Single Source of Truth** (Section XIII):
- Existing Task database table reused (no duplication)
- Chatbot must reuse existing task APIs and services
- Implementation: MCP tools call existing `backend/src/services/task.py` functions

✅ **User Isolation in AI Layer** (Section XX):
- Every chat request scoped to authenticated user
- user_id MUST always be passed to MCP tools
- AI MUST NEVER access or expose another user's data
- Implementation: JWT validation at chat endpoint, user_id passed to all tools

### Phase 3 Specific Gates

**GATE 1**: Statelessness Validation
- ❓ **Question**: Does any component maintain in-memory conversation state?
- ✅ **Answer**: NO - All state in database, conversation history loaded per request

**GATE 2**: Tool Governance Validation
- ❓ **Question**: Do agents ever access database directly?
- ✅ **Answer**: NO - All agents use MCP tools exclusively, tools wrap existing services

**GATE 3**: Single Source of Truth Validation
- ❓ **Question**: Is there any duplicate task storage or logic?
- ✅ **Answer**: NO - MCP tools call existing task service functions, Task table unchanged

**GATE 4**: Cohere API Validation
- ❓ **Question**: Are any non-Cohere LLMs used?
- ✅ **Answer**: NO - CohereClient is sole LLM interface, agents configured with Cohere

### Re-evaluation After Phase 1 Design

All gates remain GREEN after design phase. Architecture adheres to all constitutional requirements.

## Project Structure

### Documentation (this feature)

```text
specs/001-ai-chatbot/
├── spec.md              # Feature specification (completed)
├── plan.md              # This file (implementation plan)
├── research.md          # Phase 0 output (technical research - completed)
├── data-model.md        # Phase 1 output (database schema - completed)
├── quickstart.md        # Phase 1 output (developer guide - completed)
├── contracts/           # Phase 1 output (API contracts - completed)
│   ├── chat-api.yaml    # OpenAPI spec for chat endpoint
│   └── mcp-tools.md     # MCP tool schemas and contracts
├── checklists/          # Quality validation checklists
│   └── requirements.md  # Specification quality checklist (passed)
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT created yet)
```

### Source Code (repository root)

```text
backend/
├── src/
│   ├── models/          # Database models (SQLModel)
│   │   ├── user.py      # [EXISTING] User model (unchanged)
│   │   ├── task.py      # [EXISTING] Task model (unchanged)
│   │   ├── conversation.py  # [NEW] Conversation model
│   │   └── message.py   # [NEW] Message model
│   ├── services/        # Business logic layer
│   │   ├── auth.py      # [EXISTING] Authentication (unchanged)
│   │   ├── task.py      # [EXISTING] Task CRUD (unchanged)
│   │   ├── conversation.py  # [NEW] Conversation management
│   │   └── message.py   # [NEW] Message storage
│   ├── api/
│   │   ├── routes/      # FastAPI route handlers
│   │   │   ├── auth.py  # [EXISTING] Auth endpoints (unchanged)
│   │   │   ├── tasks.py # [EXISTING] Task endpoints (unchanged)
│   │   │   └── chat.py  # [NEW] Chat endpoint
│   │   ├── deps.py      # [EXISTING] Dependencies (get_current_user, get_db)
│   │   └── schemas/     # Pydantic request/response models
│   │       └── chat.py  # [NEW] Chat request/response schemas
│   ├── core/
│   │   ├── config.py    # [EXTEND] Add COHERE_API_KEY setting
│   │   └── security.py  # [EXISTING] JWT utilities (unchanged)
│   ├── ai/              # [NEW] AI chatbot module
│   │   ├── agents/      # Agent implementations
│   │   │   ├── base.py       # BaseAgent abstract class
│   │   │   ├── todo_manager.py   # TodoManagerAgent (routing)
│   │   │   ├── task_query.py     # TaskQueryAgent (list tasks)
│   │   │   ├── task_action.py    # TaskActionAgent (complete/update/delete)
│   │   │   └── add_task.py       # AddTaskSubAgent (create tasks)
│   │   ├── mcp/         # MCP server and tools
│   │   │   ├── server.py         # MCP server setup
│   │   │   ├── schemas.py        # Tool input/output schemas
│   │   │   └── tools/            # Tool handlers
│   │   │       ├── add_task.py
│   │   │       ├── list_tasks.py
│   │   │       ├── update_task.py
│   │   │       ├── complete_task.py
│   │   │       └── delete_task.py
│   │   └── llm/         # Cohere API integration
│   │       └── client.py         # CohereClient wrapper
│   └── main.py          # [EXTEND] Register chat router
├── tests/
│   ├── unit/            # Unit tests for services
│   ├── integration/     # API endpoint tests
│   │   └── test_chat_api.py  # [NEW] Chat endpoint tests
│   └── conftest.py      # Pytest fixtures
├── alembic/             # Database migrations
│   └── versions/
│       └── [timestamp]_add_conversation_message.py  # [NEW] Migration
└── requirements.txt     # [EXTEND] Add cohere, mcp-sdk

frontend/
├── src/
│   ├── app/             # Next.js App Router pages
│   │   ├── (auth)/      # [EXISTING] Auth pages (unchanged)
│   │   ├── dashboard/   # [EXTEND] Add ChatbotWidget
│   │   │   ├── layout.tsx   # [EXTEND] Include ChatbotWidget
│   │   │   └── page.tsx     # [EXISTING] Task dashboard (unchanged)
│   │   └── layout.tsx   # [EXISTING] Root layout (unchanged)
│   ├── components/      # Reusable UI components
│   │   ├── tasks/       # [EXISTING] Task components (unchanged)
│   │   └── chat/        # [NEW] Chat UI components
│   │       ├── ChatbotWidget.tsx    # Main chat interface
│   │       ├── ChatWindow.tsx       # Chat container
│   │       ├── MessageList.tsx      # Message display
│   │       └── MessageInput.tsx     # Input field
│   ├── lib/             # Utilities
│   │   ├── api.ts       # [EXISTING] API client (unchanged)
│   │   └── chat-api.ts  # [NEW] Chat API client
│   └── types/           # TypeScript type definitions
│       └── chat.ts      # [NEW] Chat-related types
├── tests/               # Frontend tests (optional)
└── package.json         # [EXTEND] Add @openai/chatkit
```

**Structure Decision**: Web application structure with separate backend/ and frontend/ directories. Phase 3 extends existing structure with new AI module in backend and chat components in frontend. Minimal changes to existing code - primarily additive integration.

## Complexity Tracking

*No violations - all constitutional requirements are met without compromise.*

| Constitutional Requirement | Implementation Approach | Verification |
|---------------------------|------------------------|--------------|
| Stateless architecture | Conversation history loaded from DB per request | Load test: verify server restart doesn't lose context |
| Tool-first design | All agents use MCP tools exclusively, no direct DB access | Code review: no `session.exec()` in agent files |
| Single source of truth | MCP tools wrap existing task service functions | Integration test: task created via chatbot appears in web UI |
| User isolation | JWT validation + user_id enforcement at tool layer | Security test: attempt cross-user task access |
| Cohere API only | CohereClient is sole LLM interface | Code review: no imports from openai/google/anthropic |

---

## Phase 0: Research (COMPLETED)

**Status**: ✅ Completed - See `research.md`

**Research Areas Resolved**:
1. ✅ MCP SDK Integration Pattern
2. ✅ Cohere API with Agents SDK Patterns
3. ✅ Stateless Conversation Storage Strategy
4. ✅ ChatKit Frontend Integration Approach
5. ✅ Error Handling and UX Patterns
6. ✅ Agent Delegation and Intent Detection

**Key Decisions Documented**:
- Use official MCP Python SDK with FastAPI integration
- Implement custom agent orchestration using Cohere SDK (not full OpenAI Agents SDK dependency)
- Store conversation history in PostgreSQL with 50-message limit per load
- Use ChatKit React components with custom API adapter
- Multi-layer error handling (tool → agent → API endpoint) with user-friendly messages
- Intent classification via Cohere NLU with system prompt guidance

---

## Phase 1: Design & Contracts (COMPLETED)

**Status**: ✅ Completed

### Artifacts Generated:

1. **data-model.md** (✅ Completed)
   - Conversation model schema
   - Message model schema
   - Existing Task/User models (confirmed no changes needed)
   - Database indexes and foreign keys
   - Query patterns for history loading
   - Alembic migration example

2. **contracts/chat-api.yaml** (✅ Completed)
   - OpenAPI 3.1 specification for `/api/{user_id}/chat` endpoint
   - Request/response schemas
   - Authentication requirements
   - Error response formats
   - Examples for all scenarios (success, errors, clarification)

3. **contracts/mcp-tools.md** (✅ Completed)
   - Input/output schemas for all 5 MCP tools
   - Tool registration patterns
   - Error handling standards
   - Security validation guidelines
   - Testing considerations

4. **quickstart.md** (✅ Completed)
   - Phase-by-phase implementation guide
   - Environment setup instructions
   - Code examples for each component
   - Testing checklist
   - Deployment checklist
   - Troubleshooting guide

### Agent Context Update

✅ Executed: `update-agent-context.ps1 -AgentType claude`
- Updated CLAUDE.md with Phase 3 technology stack
- Preserved manual additions and SDD workflow instructions

---

## Phase 2: Implementation Phases (TO BE EXECUTED)

The actual implementation will follow these phases. This plan provides the architectural guidance; `/sp.tasks` will generate granular implementation tasks.

### Phase A: Preparation & Alignment

**Goal**: Set up environment and understand existing codebase

**Activities**:
1. Review existing backend structure (`backend/src/models/`, `backend/src/services/`)
2. Review existing authentication flow (`backend/src/api/deps.py::get_current_user`)
3. Create new directory structure for AI module
4. Add environment variables (COHERE_API_KEY, COHERE_MODEL)
5. Update `requirements.txt` and `package.json` with new dependencies

**Deliverables**:
- Environment configured with Cohere API key
- New directories created (`backend/src/ai/`, `frontend/src/components/chat/`)
- Dependencies documented and installable

**Risks**:
- Cohere API key access delay → Mitigation: Use placeholder key for development, mock responses
- MCP SDK package name uncertainty → Mitigation: Check official MCP documentation, PyPI registry

---

### Phase B: MCP Server Implementation

**Goal**: Create MCP tools that wrap existing task service functions

**Activities**:
1. Define tool input/output schemas (`backend/src/ai/mcp/schemas.py`)
2. Implement tool handlers (`backend/src/ai/mcp/tools/*.py`)
   - `add_task`: wraps `services.task.create_task`
   - `list_tasks`: wraps `services.task.list_tasks` with filter logic
   - `update_task`: wraps `services.task.update_task`
   - `complete_task`: wraps `services.task.toggle_task` (set completed=True)
   - `delete_task`: wraps `services.task.delete_task`
3. Create MCP server registration (`backend/src/ai/mcp/server.py`)
4. Add user ownership validation to each tool handler
5. Implement structured error responses (success/failure with codes)

**Deliverables**:
- 5 MCP tool handlers with validation and error handling
- MCP server instance with registered tools
- Unit tests for each tool handler

**Acceptance Criteria**:
- ✅ Each tool validates user_id ownership before operations
- ✅ Each tool returns structured ToolResult (success, data, error, message)
- ✅ Tools call existing service functions (no DB access in tool code)
- ✅ Error messages are user-friendly (no technical jargon)

**Risks**:
- MCP SDK API changes → Mitigation: Pin specific SDK version, refer to official docs
- Tool input validation complexity → Mitigation: Use Pydantic Field validators

---

### Phase C: Agent System Setup

**Goal**: Implement stateless AI agents using Cohere API

**Activities**:
1. Create Cohere client wrapper (`backend/src/ai/llm/client.py`)
2. Implement BaseAgent abstract class (`backend/src/ai/agents/base.py`)
3. Implement specialized agents:
   - TodoManagerAgent: Intent routing and delegation
   - TaskQueryAgent: List tasks with filter interpretation
   - TaskActionAgent: Complete/update/delete task operations
   - AddTaskSubAgent: Task creation with title/description extraction
4. Configure system prompts for each agent
5. Implement tool calling logic (Cohere → MCP tool → result → Cohere)

**Deliverables**:
- CohereClient wrapper with chat method
- 4 agent implementations with system prompts
- Tool invocation logic with error handling
- Agent delegation pattern (TodoManager → sub-agents)

**Acceptance Criteria**:
- ✅ Agents are stateless (no instance variables for conversation state)
- ✅ Agents use MCP tools exclusively (no direct service/DB calls)
- ✅ TodoManagerAgent correctly routes to sub-agents based on intent
- ✅ All agents handle tool failures gracefully
- ✅ Agents return natural language responses

**Risks**:
- Cohere tool calling format incompatibility → Mitigation: Prototype early, adapt schemas if needed
- Intent classification accuracy → Mitigation: Iterate on system prompts, add few-shot examples

---

### Phase D: Chat API Endpoint

**Goal**: Create stateless chat endpoint that persists conversations

**Activities**:
1. Create Conversation and Message models (`backend/src/models/`)
2. Generate and apply Alembic migration for new tables
3. Implement conversation service functions:
   - `create_conversation(user_id)`
   - `load_conversation_history(conversation_id, user_id, limit=50)`
   - `store_message(conversation_id, role, content, metadata)`
4. Create chat endpoint (`backend/src/api/routes/chat.py`)
5. Implement request validation (conversation ownership, user_id matching JWT)
6. Integrate agent execution with conversation persistence
7. Register chat router in main.py

**Deliverables**:
- Conversation and Message SQLModel models
- Database migration applied successfully
- `/api/{user_id}/chat` endpoint implemented
- Conversation persistence service layer
- Integration tests for chat endpoint

**Acceptance Criteria**:
- ✅ Endpoint validates JWT and user_id match
- ✅ Conversation history reconstructed from DB on every request
- ✅ User and assistant messages stored correctly
- ✅ Agent responses include conversation_id for continuation
- ✅ Errors return user-friendly messages without crashing conversation

**Risks**:
- Migration conflicts with existing schema → Mitigation: Review migration before apply, test on dev DB
- Conversation history loading performance → Mitigation: Index on (conversation_id, created_at), limit to 50 messages

---

### Phase E: Frontend Chatbot Integration

**Goal**: Integrate ChatKit UI component into existing dashboard

**Activities**:
1. Install ChatKit package (`npm install @openai/chatkit`)
2. Create chat API client (`frontend/src/lib/chat-api.ts`)
3. Implement ChatbotWidget component (`frontend/src/components/chat/ChatbotWidget.tsx`)
4. Integrate widget into dashboard layout (`frontend/src/app/dashboard/layout.tsx`)
5. Style chatbot to match existing application theme (Tailwind CSS)
6. Implement conversation state management (messages array, loading state)
7. Handle JWT token refresh for long conversations

**Deliverables**:
- ChatbotWidget component with ChatKit integration
- Chat API client with JWT authentication
- Chatbot icon and modal UI
- Message display and input components
- Integration into existing dashboard

**Acceptance Criteria**:
- ✅ Chatbot icon visible on dashboard
- ✅ Clicking icon opens chat interface
- ✅ Messages sent to `/api/{user_id}/chat` with JWT
- ✅ Assistant responses displayed in real-time
- ✅ Conversation persists across page refreshes
- ✅ UI matches existing application style

**Risks**:
- ChatKit component compatibility with Next.js → Mitigation: Check docs, consider alternatives if needed
- JWT token expiry during chat → Mitigation: Implement token refresh logic

---

### Phase F: Error Handling & UX Polish

**Goal**: Ensure graceful error handling and friendly user experience

**Activities**:
1. Implement multi-layer error handling:
   - MCP tool layer: Validation errors, DB errors
   - Agent layer: Cohere API errors, tool failures
   - Chat endpoint layer: Auth errors, conversation not found
2. Add user-friendly error messages for common scenarios
3. Implement clarification prompts for ambiguous input
4. Add confirmation messages for all successful actions
5. Test error scenarios (task not found, invalid input, API timeout)
6. Add loading states and typing indicators in frontend

**Deliverables**:
- Comprehensive error handling at all layers
- User-friendly error message patterns
- Clarification and confirmation UX
- Frontend loading states

**Acceptance Criteria**:
- ✅ Errors never crash conversation flow
- ✅ Technical details hidden from users
- ✅ Assistant confirms all successful actions
- ✅ Assistant asks for clarification on ambiguous input
- ✅ Frontend shows loading indicator during processing

**Risks**:
- Over-verbose error messages → Mitigation: Keep messages concise, focus on next action

---

### Phase G: Testing & Validation

**Goal**: Validate end-to-end functionality and constitutional compliance

**Activities**:
1. Write integration tests for chat endpoint
2. Test natural language flows:
   - Task creation: "Add buy groceries", "Remember to call mom"
   - Task listing: "Show my tasks", "What's pending?"
   - Task completion: "Mark task 1 as done", "I finished shopping"
   - Task updates: "Change task 2 to buy vegetables"
   - Task deletion: "Delete task 3"
3. Test conversation persistence (page refresh, server restart)
4. Test multi-turn conversations (context retention over 10+ messages)
5. Security testing: Verify user isolation, cross-user access attempts
6. Performance testing: Response time under load
7. Error scenario testing: Invalid input, API failures, edge cases

**Deliverables**:
- Integration test suite for chat API
- Manual testing checklist completed
- Performance benchmarks measured
- Security validation completed

**Acceptance Criteria**:
- ✅ All natural language flows work as specified
- ✅ Conversation history persists correctly across sessions
- ✅ User isolation verified (no cross-user data leaks)
- ✅ Response time < 3 seconds for typical requests
- ✅ 50+ consecutive messages handled without errors
- ✅ Errors handled gracefully with user-friendly messages

**Risks**:
- Cohere API rate limiting during testing → Mitigation: Use test API key with higher limits or mock responses

---

## Architecture Decision Points

### Decision 1: Agent Architecture Pattern

**Context**: How to structure AI agents that delegate to specialized sub-agents

**Options Considered**:
1. Single monolithic agent with all tools
2. Hierarchical agents (TodoManager → sub-agents) with delegation
3. Tool-per-agent flat structure

**Decision**: Hierarchical agents with TodoManagerAgent as router

**Rationale**:
- Clear separation of concerns (routing vs. execution)
- TodoManagerAgent focuses solely on intent detection
- Sub-agents have focused responsibilities and simpler prompts
- Easier to test and debug individual agents
- Follows OpenAI Agents SDK conceptual patterns

**Trade-offs**:
- ➕ Better maintainability and testability
- ➕ Simpler prompts for sub-agents
- ➖ Additional layer of indirection (latency increase ~100-200ms)
- ➖ More code to maintain

**📋 ADR Suggestion**: This is a significant architectural decision affecting system design and maintainability. Consider documenting with:
```
/sp.adr agent-hierarchy-pattern
```

---

### Decision 2: Conversation History Loading Strategy

**Context**: How to handle growing conversation history for stateless operation

**Options Considered**:
1. Load full conversation history on every request
2. Load last N messages (e.g., 50) with rolling window
3. Implement conversation summarization + recent messages
4. Use Redis cache for recent conversations

**Decision**: Load last 50 messages with database query limit

**Rationale**:
- Simple implementation with single query
- Most conversations under 50 messages (based on user story scenarios)
- Database index on (conversation_id, created_at) makes query efficient
- Avoids additional dependencies (Redis)
- Deferrable to future phase if performance issues arise

**Trade-offs**:
- ➕ Simple implementation
- ➕ No additional infrastructure
- ➕ Predictable performance
- ➖ May lose context for very long conversations
- ➖ Slightly higher DB load than caching approach

**Mitigation**: Monitor conversation length distribution in production, implement pagination or summarization if needed

---

### Decision 3: MCP Tool Ownership Validation

**Context**: Where to enforce user_id ownership checks (tool layer vs. service layer)

**Options Considered**:
1. Enforce in service layer (existing approach)
2. Enforce in MCP tool layer (additional check)
3. Rely solely on JWT validation at API layer

**Decision**: Enforce in both service layer (existing) AND MCP tool layer (defense in depth)

**Rationale**:
- Defense in depth security principle
- Service layer already has checks (maintain for web UI)
- MCP tool layer adds second validation (protects against agent prompt injection)
- Minimal performance overhead (<1ms per check)
- Aligns with constitutional requirement FR-018

**Trade-offs**:
- ➕ Stronger security posture
- ➕ Protects against prompt injection attacks
- ➖ Slight code duplication (service + tool layer)
- ➖ Minimal performance overhead

**Security Principle**: Never trust agent-generated user_id values - always use authenticated JWT user_id

---

### Decision 4: Cohere vs. OpenAI Agents SDK

**Context**: How to implement agent patterns (OpenAI SDK vs. custom with Cohere)

**Options Considered**:
1. Use full OpenAI Agents SDK with OpenAI API (rejected per constitution)
2. Use OpenAI Agents SDK with Cohere backend (experimental, unsupported)
3. Custom agent implementation following OpenAI patterns with Cohere API

**Decision**: Custom agent implementation following OpenAI Agents SDK patterns, using Cohere API directly

**Rationale**:
- Constitutional requirement: Cohere API only (FR-025)
- OpenAI Agents SDK not designed for non-OpenAI backends
- OpenAI patterns (Agent, Runner, Tools) are conceptual and can be replicated
- Direct Cohere integration provides full control and flexibility
- Avoids heavyweight dependency for concepts we can implement simply

**Trade-offs**:
- ➕ Full Cohere API control
- ➕ Constitutional compliance
- ➕ Lighter dependency footprint
- ➖ Manual implementation of agent orchestration
- ➖ No built-in agent debugging tools from SDK

**Implementation**: BaseAgent class provides abstraction, concrete agents implement specific behaviors

---

## Testing Strategy

### Unit Tests

**Scope**: Individual components in isolation

**Coverage**:
- MCP tool handlers (5 tools × 4 test cases each = 20 tests)
  - Success case
  - Not found error
  - Unauthorized error
  - Validation error
- Conversation service functions
  - create_conversation
  - load_conversation_history (with limit)
  - store_message
- Agent logic (mocked Cohere responses)
  - Intent detection
  - Tool invocation
  - Error handling

**Tools**: pytest with fixtures for database session, mocked Cohere client

---

### Integration Tests

**Scope**: API endpoints with database

**Coverage**:
- `/api/{user_id}/chat` endpoint
  - New conversation creation
  - Continuing existing conversation
  - User_id mismatch (403 error)
  - Invalid JWT (401 error)
  - Conversation not found (404 error)
  - Task operations via chat (end-to-end)

**Tools**: pytest with TestClient, test database fixture

---

### End-to-End Tests

**Scope**: Full flow from frontend to database

**Coverage**:
- Task creation via chat → task appears in web UI
- Task completion via chat → status updates in web UI
- Conversation persistence across page refresh
- Multi-turn conversations (10+ messages)

**Tools**: Manual testing checklist, optional Playwright for automation

---

### Security Tests

**Scope**: User isolation and authorization

**Coverage**:
- User A cannot access User B's conversations
- User A cannot modify User B's tasks via chatbot
- Invalid JWT rejected at chat endpoint
- Expired JWT triggers re-authentication

**Tools**: pytest with multiple user fixtures, security testing scenarios

---

### Performance Tests

**Scope**: Response time and scalability

**Metrics**:
- Chat response time < 3 seconds (SC-005)
- Conversation history loading time
- Cohere API latency
- Database query performance

**Tools**: pytest-benchmark, manual timing with logging

---

## Non-Functional Requirements

### Performance

| Metric | Target | Measurement |
|--------|--------|-------------|
| Chat response time (p95) | < 3 seconds | Log response time at chat endpoint |
| Conversation history load time | < 100ms | Database query timing |
| Cohere API latency | < 2 seconds | HTTP request timing |
| Concurrent users supported | 50+ | Load testing with simulated users |

### Reliability

| Metric | Target | Strategy |
|--------|--------|----------|
| Conversation persistence | 100% | Database transactions, ACID guarantees |
| Error recovery | Graceful degradation | Multi-layer error handling |
| Stateless operation | 100% | No in-memory state, DB-backed history |

### Security

| Requirement | Implementation | Verification |
|-------------|----------------|--------------|
| JWT validation | Existing `get_current_user` dependency | Integration tests |
| User isolation | user_id checks at tool and service layers | Security tests |
| Secret management | Environment variables for COHERE_API_KEY | Code review, .env template |
| No sensitive logging | No API keys or passwords in logs | Log review |

### Observability

| Component | Logging | Metrics |
|-----------|---------|---------|
| Chat endpoint | Request/response, user_id, conversation_id | Request count, latency |
| Agent execution | Intent, tool calls, errors | Agent execution time |
| MCP tools | Tool name, input, result | Tool invocation count |
| Cohere API | Request ID, token usage | API latency, cost |

---

## Deployment Considerations

### Environment Variables

Required in production `.env`:

```env
# Existing
DATABASE_URL=postgresql://...
JWT_SECRET=...
JWT_ALGORITHM=HS256

# Phase 3 New
COHERE_API_KEY=sk-...  # From Cohere dashboard
COHERE_MODEL=command-r-plus  # Or latest model
MAX_CONVERSATION_HISTORY=50  # Message limit per load
```

### Database Migration

Before deployment:

```bash
# Generate migration
alembic revision --autogenerate -m "Add conversation and message tables"

# Review generated migration file
# Verify indexes and foreign keys

# Apply to production database
alembic upgrade head
```

### Dependency Installation

Backend:

```bash
cd backend
pip install -r requirements.txt
# Verify: python -c "import cohere; import mcp"
```

Frontend:

```bash
cd frontend
npm install
# Verify: ls node_modules/@openai/chatkit
```

### Monitoring Setup

Post-deployment monitoring:

1. **Cohere API Usage**: Monitor request volume and costs in Cohere dashboard
2. **Database Growth**: Track conversation and message table sizes
3. **Error Rates**: Monitor chat endpoint error responses (4xx, 5xx)
4. **Performance**: Track chat response time percentiles (p50, p95, p99)

---

## Risk Analysis

### Risk 1: Cohere API Reliability

**Likelihood**: Medium | **Impact**: High

**Mitigation**:
- Implement request retry logic with exponential backoff
- Cache Cohere responses for identical queries (future optimization)
- Monitor API status and set up alerts
- Have fallback error messages ready

**Contingency**: If Cohere API is down, chat endpoint returns graceful error message, conversation state preserved

---

### Risk 2: Conversation History Growth

**Likelihood**: High (expected) | **Impact**: Medium

**Mitigation**:
- Implement 50-message limit per load (prevents unbounded growth impact)
- Index (conversation_id, created_at) for efficient queries
- Monitor database size and query performance
- Plan for archival strategy in future phase

**Contingency**: If performance degrades, implement conversation pruning or pagination

---

### Risk 3: Natural Language Understanding Accuracy

**Likelihood**: Medium | **Impact**: Medium

**Mitigation**:
- Iterative prompt engineering with real user testing
- Implement clarification prompts for low-confidence intents
- Log misinterpretations for continuous improvement
- Provide clear command examples in UI

**Contingency**: Users can always fall back to web UI for precise control

---

### Risk 4: Agent Prompt Injection Attacks

**Likelihood**: Low | **Impact**: High

**Mitigation**:
- Never trust agent-generated user_id (always use JWT)
- Validate user_id ownership at both tool and service layers
- Sanitize user input (existing validation in service layer)
- Review Cohere security best practices
- Implement rate limiting per user (infrastructure level)

**Contingency**: Security validation at multiple layers prevents data leakage

---

## Success Criteria Validation

Mapping success criteria from spec.md to implementation validation:

| Success Criterion | Implementation Validation | Status |
|-------------------|---------------------------|--------|
| SC-001: Task creation < 10 seconds | Manual timing during testing | ✅ Achievable (Cohere < 2s + DB < 1s + overhead < 7s) |
| SC-002: 5+ NL phrasings interpreted | Agent prompt engineering + testing | ✅ Achievable (Cohere NLU capability) |
| SC-003: 95% operation success rate | Integration testing + user testing | ✅ Achievable (error handling + validation) |
| SC-004: 100% persistence reliability | Database ACID guarantees | ✅ Guaranteed (PostgreSQL transactions) |
| SC-005: Response < 3 seconds | Performance testing + monitoring | ✅ Achievable (target margins built in) |
| SC-006: Zero sync lag | Shared Task table, immediate consistency | ✅ Guaranteed (single source of truth) |
| SC-007: 100% clarification on ambiguity | Agent logic + prompt engineering | ✅ Achievable (fallback to clarification) |
| SC-008: Zero technical jargon | Error message review + testing | ✅ Achievable (user-friendly message map) |
| SC-009: Zero data leaks | Security testing + validation | ✅ Achievable (defense in depth) |
| SC-010: 50+ messages without crash | Conversation limit + error handling | ✅ Achievable (stateless + history limit) |
| SC-011: 90% first-attempt success | User testing + iteration | ⏳ Requires post-deployment measurement |
| SC-012: Graceful API failure recovery | Error handling + fallback messages | ✅ Achievable (multi-layer error handling) |

---

## Next Steps

### Immediate Actions (Post-Planning)

1. ✅ **Planning Complete**: This plan document created
2. **Generate Implementation Tasks**: Run `/sp.tasks` to create tasks.md
3. **Begin Phase A**: Environment setup and preparation
4. **Obtain Cohere API Key**: Sign up, generate key, add to `.env`

### Implementation Sequence

The implementation will follow the phases outlined above (A → B → C → D → E → F → G). Each phase has clear deliverables and acceptance criteria.

### After Phase 3 Completion

1. **User Testing**: Gather feedback on natural language interaction patterns
2. **Performance Monitoring**: Track Cohere API usage, costs, and response times
3. **Iteration**: Refine prompts and error messages based on real usage
4. **Phase 4/5 Planning**: Advanced features (multi-conversation management, etc.)

---

**Implementation Plan Completed**: 2026-01-13
**Ready For**: `/sp.tasks` command to generate granular implementation tasks
**Questions?**: Refer to research.md, data-model.md, quickstart.md, and contracts/
