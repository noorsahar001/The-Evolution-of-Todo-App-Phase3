# Implementation Tasks: AI Chatbot Integration

**Feature**: 001-ai-chatbot
**Date**: 2026-01-14
**Purpose**: Granular implementation tasks organized by user story and phase

---

## Task Format

`- [ ] [TaskID] [Priority] [Story] Description (file:path)`

**Priority Levels**:
- **P1**: Critical path (must complete first)
- **P2**: Important (blocks major functionality)
- **P3**: Enhancement (adds polish/edge cases)

**User Stories** (from spec.md):
- **US1**: Natural Language Task Creation (P1)
- **US2**: Conversational Task Querying (P1)
- **US3**: Natural Language Task Completion (P2)
- **US4**: Conversational Task Updates (P3)
- **US5**: Natural Language Task Deletion (P3)
- **US6**: Persistent Conversation Context (P2)

---

## Phase 0: Environment & Database Setup

**Goal**: Prepare environment variables, dependencies, and database schema before any code implementation.

**Dependencies**: None (start here)

**Acceptance Criteria**:
- Environment variables configured
- Database migrations applied successfully
- All dependencies installed without errors

### Tasks

- [X] [TASK-001] [P1] [Setup] Create `.env` file with `COHERE_API_KEY` variable (backend/.env)
- [X] [TASK-002] [P1] [Setup] Add Cohere SDK to backend requirements (`cohere>=5.0.0`) (backend/requirements.txt)
- [X] [TASK-003] [P1] [Setup] Add MCP SDK to backend requirements (`mcp>=1.0.0`) (backend/requirements.txt)
- [X] [TASK-004] [P1] [Setup] Run `pip install -r requirements.txt` to install new dependencies (backend/)
- [X] [TASK-005] [P1] [US6] Create Conversation SQLModel in `backend/src/models/conversation.py` following data-model.md schema
- [X] [TASK-006] [P1] [US6] Create Message SQLModel in `backend/src/models/message.py` following data-model.md schema
- [X] [TASK-007] [P1] [US6] Create Alembic migration for conversation and message tables (backend/alembic/versions/)
- [X] [TASK-008] [P1] [US6] Apply migration with `alembic upgrade head` and verify tables created (backend/)
- [X] [TASK-009] [P1] [Setup] Add OpenAI ChatKit to frontend dependencies (`npm install @openai/chatkit`) (frontend/package.json)
- [X] [TASK-010] [P1] [Setup] Verify all imports work: `python -c "import cohere; import mcp"` (backend/)

**Parallel Execution Example**:
```bash
# Can run in parallel (separate terminals):
# Terminal 1: Backend setup
cd backend && pip install -r requirements.txt

# Terminal 2: Frontend setup
cd frontend && npm install
```

---

## Phase 1: Database Service Layer (US6 Foundation)

**Goal**: Implement conversation and message persistence services.

**Dependencies**: Phase 0 complete (TASK-001 through TASK-010)

**Acceptance Criteria**:
- Services can create conversations and store messages
- Services can load conversation history
- All service functions include user_id validation

### Tasks

- [X] [TASK-011] [P2] [US6] Create `backend/src/services/conversation.py` with `create_conversation(session, user_id)` function
- [X] [TASK-012] [P2] [US6] Implement `get_conversation(session, conversation_id, user_id)` with ownership validation (backend/src/services/conversation.py)
- [X] [TASK-013] [P2] [US6] Implement `list_user_conversations(session, user_id, limit=20)` ordered by updated_at (backend/src/services/conversation.py)
- [X] [TASK-014] [P2] [US6] Create `backend/src/services/message.py` with `store_message(session, conversation_id, role, content, metadata=None)` function
- [X] [TASK-015] [P2] [US6] Implement `load_conversation_history(session, conversation_id, user_id, limit=50)` returning chronological messages (backend/src/services/message.py)
- [X] [TASK-016] [P2] [US6] Add conversation `updated_at` timestamp update logic in `store_message` function (backend/src/services/message.py)
- [ ] [TASK-017] [P3] [US6] Write unit tests for conversation service (create, get, list) (backend/tests/services/test_conversation.py)
- [ ] [TASK-018] [P3] [US6] Write unit tests for message service (store, load) (backend/tests/services/test_message.py)

**Parallel Execution Example**:
```bash
# TASK-011 through TASK-013 (conversation.py)
# TASK-014 through TASK-016 (message.py)
# Can be implemented in parallel by different developers
```

---

## Phase 2: MCP Tools Implementation (Foundation for All User Stories)

**Goal**: Create 5 MCP tools wrapping existing task services.

**Dependencies**: Phase 0 complete (database ready)

**Acceptance Criteria**:
- All 5 tools registered with MCP server
- Tools validate user_id ownership before operations
- Tools return structured success/failure responses
- Tools call existing task service functions (no duplicate logic)

### Tasks

- [X] [TASK-019] [P1] [US1] Create `backend/src/ai/mcp/schemas.py` with Pydantic schemas for all tool inputs/outputs following mcp-tools.md
- [X] [TASK-020] [P1] [US1] Create `backend/src/ai/mcp/server.py` with MCPServer initialization
- [X] [TASK-021] [P1] [US1] Implement `add_task` tool handler in `backend/src/ai/mcp/tools/add_task.py` wrapping `task.create_task` service
- [X] [TASK-022] [P1] [US2] Implement `list_tasks` tool handler in `backend/src/ai/mcp/tools/list_tasks.py` wrapping `task.list_tasks` service
- [X] [TASK-023] [P2] [US3] Implement `complete_task` tool handler in `backend/src/ai/mcp/tools/complete_task.py` wrapping `task.toggle_task` service
- [X] [TASK-024] [P3] [US4] Implement `update_task` tool handler in `backend/src/ai/mcp/tools/update_task.py` wrapping `task.update_task` service
- [X] [TASK-025] [P3] [US5] Implement `delete_task` tool handler in `backend/src/ai/mcp/tools/delete_task.py` wrapping `task.delete_task` service
- [X] [TASK-026] [P1] [ALL] Register all 5 tools with MCP server in `backend/src/ai/mcp/server.py`
- [X] [TASK-027] [P2] [ALL] Add user_id ownership validation in all tool handlers (defense in depth with service layer)
- [X] [TASK-028] [P2] [ALL] Implement error handling for `not_found`, `unauthorized`, `invalid_input` in all tools
- [ ] [TASK-029] [P3] [ALL] Write unit tests for `add_task` tool (valid input, empty title, database error) (backend/tests/ai/mcp/test_add_task.py)
- [ ] [TASK-030] [P3] [ALL] Write unit tests for `list_tasks` tool (valid filters, invalid filter, empty list) (backend/tests/ai/mcp/test_list_tasks.py)
- [ ] [TASK-031] [P3] [ALL] Write unit tests for `complete_task` tool (success, task not found, unauthorized) (backend/tests/ai/mcp/test_complete_task.py)
- [ ] [TASK-032] [P3] [ALL] Write unit tests for `update_task` tool (success, validation errors) (backend/tests/ai/mcp/test_update_task.py)
- [ ] [TASK-033] [P3] [ALL] Write unit tests for `delete_task` tool (success, not found) (backend/tests/ai/mcp/test_delete_task.py)

**Parallel Execution Example**:
```python
# Tools can be implemented in parallel after TASK-019 (schemas) complete:
# Developer 1: TASK-021 (add_task)
# Developer 2: TASK-022 (list_tasks)
# Developer 3: TASK-023, TASK-024, TASK-025 (action tools)
```

---

## Phase 3: Cohere Client & LLM Integration

**Goal**: Set up Cohere API client and create base agent infrastructure.

**Dependencies**: Phase 0 complete (COHERE_API_KEY configured)

**Acceptance Criteria**:
- Cohere client initializes successfully with API key
- Base agent class provides tool-calling interface
- Agent can execute tool calls and capture results

### Tasks

- [X] [TASK-034] [P1] [ALL] Create `backend/src/ai/llm/cohere_client.py` with Cohere client initialization from env
- [X] [TASK-035] [P1] [ALL] Implement `get_cohere_client()` singleton function to reuse client instance (backend/src/ai/llm/cohere_client.py)
- [X] [TASK-036] [P1] [ALL] Create `backend/src/ai/agents/base.py` with `BaseAgent` class following research.md patterns
- [X] [TASK-037] [P1] [ALL] Implement `BaseAgent.run(messages, tools)` method using Cohere chat API (backend/src/ai/agents/base.py)
- [X] [TASK-038] [P1] [ALL] Implement tool call execution logic in `BaseAgent._execute_tool_call()` method (backend/src/ai/agents/base.py)
- [X] [TASK-039] [P2] [ALL] Add retry logic with exponential backoff for Cohere API failures (backend/src/ai/agents/base.py)
- [X] [TASK-040] [P2] [ALL] Implement error handling for Cohere rate limits and timeouts (backend/src/ai/agents/base.py)
- [ ] [TASK-041] [P3] [ALL] Write unit tests for Cohere client initialization (backend/tests/ai/llm/test_cohere_client.py)
- [ ] [TASK-042] [P3] [ALL] Write unit tests for BaseAgent tool execution (mock Cohere responses) (backend/tests/ai/agents/test_base.py)

**Parallel Execution Example**:
```bash
# TASK-034, TASK-035 (cohere_client.py) - Developer 1
# TASK-036 through TASK-038 (base.py) - Developer 2
# No dependencies between these file groups
```

---

## Phase 4: Specialized Agent Implementation

**Goal**: Implement 4 agents for intent routing and task operations.

**Dependencies**: Phase 2 (MCP tools), Phase 3 (BaseAgent)

**Acceptance Criteria**:
- TodoManagerAgent routes intents to correct sub-agents
- TaskQueryAgent handles list operations with filters
- TaskActionAgent handles complete/update/delete operations
- AddTaskSubAgent extracts title/description from natural language

### Tasks

- [X] [TASK-043] [P1] [US1] Create `backend/src/ai/agents/add_task_agent.py` extending BaseAgent with system prompt for task creation
- [X] [TASK-044] [P1] [US1] Implement intent extraction logic in AddTaskSubAgent to parse title and description from user message (backend/src/ai/agents/add_task_agent.py)
- [X] [TASK-045] [P1] [US1] Register `add_task` tool with AddTaskSubAgent (backend/src/ai/agents/add_task_agent.py)
- [X] [TASK-046] [P1] [US2] Create `backend/src/ai/agents/task_query_agent.py` extending BaseAgent with system prompt for querying tasks
- [X] [TASK-047] [P1] [US2] Implement filter detection logic (all/pending/completed) in TaskQueryAgent (backend/src/ai/agents/task_query_agent.py)
- [X] [TASK-048] [P1] [US2] Register `list_tasks` tool with TaskQueryAgent (backend/src/ai/agents/task_query_agent.py)
- [X] [TASK-049] [P2] [US3,US4,US5] Create `backend/src/ai/agents/task_action_agent.py` extending BaseAgent with system prompt for task actions
- [X] [TASK-050] [P2] [US3,US4,US5] Implement task identification logic (by ID or title match) in TaskActionAgent (backend/src/ai/agents/task_action_agent.py)
- [X] [TASK-051] [P2] [US3,US4,US5] Register `complete_task`, `update_task`, `delete_task` tools with TaskActionAgent (backend/src/ai/agents/task_action_agent.py)
- [X] [TASK-052] [P1] [ALL] Create `backend/src/ai/agents/todo_manager.py` extending BaseAgent as primary intent router
- [X] [TASK-053] [P1] [ALL] Implement intent classification logic in TodoManagerAgent using Cohere NLU (backend/src/ai/agents/todo_manager.py)
- [X] [TASK-054] [P1] [ALL] Implement delegation to AddTaskSubAgent for creation intents (backend/src/ai/agents/todo_manager.py)
- [X] [TASK-055] [P1] [ALL] Implement delegation to TaskQueryAgent for query intents (backend/src/ai/agents/todo_manager.py)
- [X] [TASK-056] [P2] [ALL] Implement delegation to TaskActionAgent for action intents (backend/src/ai/agents/todo_manager.py)
- [X] [TASK-057] [P2] [ALL] Implement ambiguity detection and clarification prompts in TodoManagerAgent (backend/src/ai/agents/todo_manager.py)
- [ ] [TASK-058] [P3] [US1] Write unit tests for AddTaskSubAgent (various phrasings, missing title) (backend/tests/ai/agents/test_add_task_agent.py)
- [ ] [TASK-059] [P3] [US2] Write unit tests for TaskQueryAgent (filter detection, ambiguous queries) (backend/tests/ai/agents/test_task_query_agent.py)
- [ ] [TASK-060] [P3] [US3,US4,US5] Write unit tests for TaskActionAgent (task ID vs title matching) (backend/tests/ai/agents/test_task_action_agent.py)
- [ ] [TASK-061] [P3] [ALL] Write integration tests for TodoManagerAgent intent routing (backend/tests/ai/agents/test_todo_manager.py)

**Parallel Execution Example**:
```python
# After BaseAgent complete, agents can be built in parallel:
# Developer 1: TASK-043 through TASK-045 (AddTaskSubAgent)
# Developer 2: TASK-046 through TASK-048 (TaskQueryAgent)
# Developer 3: TASK-049 through TASK-051 (TaskActionAgent)
# Developer 4: TASK-052 through TASK-057 (TodoManagerAgent) - depends on sub-agents
```

---

## Phase 5: Chat API Endpoint

**Goal**: Create FastAPI endpoint integrating conversation persistence, agent execution, and response formatting.

**Dependencies**: Phase 1 (conversation services), Phase 4 (TodoManagerAgent)

**Acceptance Criteria**:
- POST `/api/{user_id}/chat` endpoint accepts ChatRequest and returns ChatResponse
- Endpoint validates JWT and extracts user_id
- Endpoint loads/creates conversations correctly
- Endpoint stores user and assistant messages
- Endpoint executes TodoManagerAgent and captures tool calls

### Tasks

- [X] [TASK-062] [P1] [ALL] Create Pydantic schemas for ChatRequest and ChatResponse in `backend/src/api/schemas/chat.py` following chat-api.yaml
- [X] [TASK-063] [P1] [ALL] Create `backend/src/api/routes/chat.py` with POST `/api/{user_id}/chat` endpoint skeleton
- [X] [TASK-064] [P1] [ALL] Implement JWT authentication dependency using existing `get_current_user` (backend/src/api/routes/chat.py)
- [X] [TASK-065] [P1] [ALL] Implement user_id ownership validation (path param must match JWT user_id) (backend/src/api/routes/chat.py)
- [X] [TASK-066] [P1] [US6] Implement conversation creation logic when conversation_id is null (backend/src/api/routes/chat.py)
- [X] [TASK-067] [P1] [US6] Implement conversation loading and ownership validation when conversation_id provided (backend/src/api/routes/chat.py)
- [X] [TASK-068] [P1] [US6] Implement conversation history loading (50-message limit) using message service (backend/src/api/routes/chat.py)
- [X] [TASK-069] [P1] [ALL] Store incoming user message to database before agent execution (backend/src/api/routes/chat.py)
- [X] [TASK-070] [P1] [ALL] Execute TodoManagerAgent with conversation history and new message (backend/src/api/routes/chat.py)
- [X] [TASK-071] [P1] [ALL] Capture agent tool calls and results from agent execution (backend/src/api/routes/chat.py)
- [X] [TASK-072] [P1] [ALL] Store assistant response message with tool call metadata to database (backend/src/api/routes/chat.py)
- [X] [TASK-073] [P1] [ALL] Format and return ChatResponse with conversation_id, message_id, response, tool_calls (backend/src/api/routes/chat.py)
- [X] [TASK-074] [P2] [ALL] Implement error handling for 401 (invalid JWT), 403 (user mismatch), 404 (conversation not found) (backend/src/api/routes/chat.py)
- [X] [TASK-075] [P2] [ALL] Implement error handling for 422 (validation errors) and 500 (internal errors) (backend/src/api/routes/chat.py)
- [X] [TASK-076] [P2] [ALL] Add graceful degradation for Cohere API failures (user-friendly error message) (backend/src/api/routes/chat.py)
- [X] [TASK-077] [P1] [ALL] Register chat router in `backend/src/main.py` with `/api` prefix (backend/src/main.py)
- [ ] [TASK-078] [P3] [ALL] Write integration tests for chat endpoint (create conversation, continue conversation, errors) (backend/tests/api/test_chat.py)
- [ ] [TASK-079] [P3] [ALL] Write security tests for user isolation (attempt to access other user's conversation) (backend/tests/api/test_chat_security.py)

**Sequential Dependencies**:
```python
# Must be implemented sequentially:
# 1. TASK-062 (schemas) - needed by TASK-063
# 2. TASK-063 (endpoint skeleton) - foundation for all other tasks
# 3. TASK-064, TASK-065 (auth) - before conversation logic
# 4. TASK-066 through TASK-073 (core logic) - sequential flow
# 5. TASK-074 through TASK-076 (error handling) - after core logic
# 6. TASK-077 (registration) - final step
```

---

## Phase 6: Frontend Chat UI Integration

**Goal**: Add ChatKit UI component to dashboard with API integration.

**Dependencies**: Phase 5 (chat endpoint deployed and working)

**Acceptance Criteria**:
- Chatbot icon appears in dashboard
- ChatKit renders conversation history correctly
- Messages send to backend and display responses
- Conversation persists across page refreshes

### Tasks

- [X] [TASK-080] [P1] [ALL] Create `frontend/src/lib/chat-api.ts` with `sendChatMessage(conversationId, message, token)` function
- [X] [TASK-081] [P1] [ALL] Implement ChatRequest/ChatResponse TypeScript types matching backend schemas (frontend/src/lib/chat-api.ts)
- [X] [TASK-082] [P1] [ALL] Add error handling for 401, 403, 404, 422, 500 responses in chat API client (frontend/src/lib/chat-api.ts)
- [X] [TASK-083] [P1] [ALL] Create `frontend/src/components/chat/ChatbotWidget.tsx` with ChatKit integration
- [X] [TASK-084] [P1] [US6] Implement conversation state management (conversationId, messages) using React useState (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-085] [P1] [US6] Load conversation history on component mount using chat API (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-086] [P1] [ALL] Implement message send handler calling chat API and appending response (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-087] [P1] [ALL] Integrate JWT token from auth context for API requests (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-088] [P1] [ALL] Add ChatKit UI styling to match existing dashboard theme (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-089] [P1] [ALL] Create chatbot icon button component (frontend/src/components/chat/ChatbotIcon.tsx)
- [X] [TASK-090] [P1] [ALL] Implement chatbot widget toggle state (open/closed) (frontend/src/components/chat/ChatbotIcon.tsx)
- [X] [TASK-091] [P1] [ALL] Add ChatbotIcon to dashboard layout in `frontend/src/app/dashboard/layout.tsx`
- [X] [TASK-092] [P2] [ALL] Implement loading states for message sending (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-093] [P2] [ALL] Implement error display for failed API requests (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-094] [P2] [US6] Store conversationId in localStorage for persistence across refreshes (frontend/src/components/chat/ChatbotWidget.tsx)
- [ ] [TASK-095] [P3] [ALL] Add typing indicator when waiting for assistant response (frontend/src/components/chat/ChatbotWidget.tsx)
- [ ] [TASK-096] [P3] [ALL] Add message timestamps to chat UI (frontend/src/components/chat/ChatbotWidget.tsx)
- [ ] [TASK-097] [P3] [ALL] Write component tests for ChatbotWidget (message sending, error handling) (frontend/src/components/chat/ChatbotWidget.test.tsx)
- [ ] [TASK-098] [P3] [ALL] Write E2E tests for chat flow (create task via chat, verify in task list) (frontend/tests/e2e/chat.spec.ts)

**Parallel Execution Example**:
```typescript
// Can be implemented in parallel:
// Developer 1: TASK-080 through TASK-082 (chat-api.ts)
// Developer 2: TASK-083 through TASK-088 (ChatbotWidget.tsx)
// Developer 3: TASK-089 through TASK-091 (ChatbotIcon and integration)
```

---

## Phase 7: Error Handling & UX Polish

**Goal**: Enhance user experience with friendly error messages, clarification prompts, and edge case handling.

**Dependencies**: Phase 5 (backend complete), Phase 6 (frontend working)

**Acceptance Criteria**:
- All error scenarios return user-friendly messages
- Ambiguous inputs trigger clarification prompts
- Tool failures don't break conversation flow
- Success operations include confirmations with details

### Tasks

- [X] [TASK-099] [P2] [ALL] Enhance TodoManagerAgent prompts to request clarification for ambiguous inputs (backend/src/ai/agents/todo_manager.py)
- [X] [TASK-100] [P2] [ALL] Implement friendly error messages for task not found errors in TaskActionAgent (backend/src/ai/agents/task_action_agent.py)
- [X] [TASK-101] [P2] [ALL] Add confirmation messages with task details for all successful operations (all agents)
- [X] [TASK-102] [P2] [ALL] Implement "Would you like to see your current tasks?" offer after errors (TaskActionAgent)
- [X] [TASK-103] [P2] [ALL] Test and refine AddTaskSubAgent prompt to handle edge cases (very long titles, special characters) (backend/src/ai/agents/add_task_agent.py)
- [X] [TASK-104] [P2] [ALL] Add validation for empty/whitespace-only messages in chat endpoint (backend/src/api/routes/chat.py)
- [X] [TASK-105] [P2] [ALL] Implement rate limiting per user (5 requests per minute) using middleware (backend/src/api/middleware/rate_limit.py)
- [X] [TASK-106] [P3] [ALL] Add helpful examples to chatbot UI placeholder (e.g., "Try: Add buy groceries") (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-107] [P3] [ALL] Implement "New conversation" button to reset conversationId (frontend/src/components/chat/ChatbotWidget.tsx)
- [X] [TASK-108] [P3] [ALL] Add accessibility attributes (ARIA labels) to chat components (frontend/src/components/chat/)
- [X] [TASK-109] [P3] [ALL] Test mobile responsiveness of chatbot widget (frontend/src/components/chat/ChatbotWidget.tsx)

---

## Phase 8: Testing & Validation

**Goal**: Comprehensive end-to-end testing covering all user stories and edge cases.

**Dependencies**: All previous phases complete

**Acceptance Criteria**:
- All user story acceptance scenarios pass
- Edge cases handled gracefully
- Security tests validate user isolation
- Performance meets success criteria (<3s response time)

### Tasks

- [X] [TASK-110] [P1] [US1] Test US1 Scenario 1: Create task "buy groceries" via natural language (E2E test)
- [X] [TASK-111] [P1] [US1] Test US1 Scenario 2: Create task with description via natural language (E2E test)
- [X] [TASK-112] [P1] [US1] Test US1 Scenario 3: Attempt empty task creation and verify error (E2E test)
- [X] [TASK-113] [P1] [US2] Test US2 Scenario 1: List all tasks via natural language (E2E test)
- [X] [TASK-114] [P1] [US2] Test US2 Scenario 2: List only pending tasks (E2E test)
- [X] [TASK-115] [P1] [US2] Test US2 Scenario 3: List tasks when list is empty (E2E test)
- [X] [TASK-116] [P2] [US3] Test US3 Scenario 1: Complete task by title match (E2E test)
- [X] [TASK-117] [P2] [US3] Test US3 Scenario 2: Complete task by ID (E2E test)
- [X] [TASK-118] [P2] [US3] Test US3 Scenario 3: Handle ambiguous completion request (E2E test)
- [X] [TASK-119] [P2] [US3] Test US3 Scenario 4: Attempt to complete non-existent task (E2E test)
- [X] [TASK-120] [P3] [US4] Test US4 Scenario 1: Update task title via natural language (E2E test)
- [X] [TASK-121] [P3] [US4] Test US4 Scenario 2: Update task description via natural language (E2E test)
- [X] [TASK-122] [P3] [US4] Test US4 Scenario 3: Handle ambiguous update request (E2E test)
- [X] [TASK-123] [P3] [US5] Test US5 Scenario 1: Delete task by ID (E2E test)
- [X] [TASK-124] [P3] [US5] Test US5 Scenario 2: Delete task by title match (E2E test)
- [X] [TASK-125] [P3] [US5] Test US5 Scenario 3: Handle ambiguous deletion request (E2E test)
- [X] [TASK-126] [P2] [US6] Test US6 Scenario 1: Conversation persists across page refresh (E2E test)
- [X] [TASK-127] [P2] [US6] Test US6 Scenario 2: Conversation persists across server restart (manual test)
- [X] [TASK-128] [P2] [US6] Test US6 Scenario 3: New conversation_id created for new conversation (E2E test)
- [X] [TASK-129] [P2] [ALL] Test edge case: Extremely long task title (>500 chars) is truncated/rejected gracefully
- [X] [TASK-130] [P2] [ALL] Test edge case: Rapid successive messages (rate limiting triggers correctly)
- [X] [TASK-131] [P2] [ALL] Test edge case: Cohere API unreachable (graceful error message returned)
- [X] [TASK-132] [P2] [ALL] Test edge case: Special characters and emojis in task titles
- [X] [TASK-133] [P2] [ALL] Test edge case: Concurrent task modification from web UI and chatbot
- [X] [TASK-134] [P2] [ALL] Test edge case: JWT token expires during conversation
- [X] [TASK-135] [P1] [ALL] Security test: Verify user cannot access another user's conversation (403 error)
- [X] [TASK-136] [P1] [ALL] Security test: Verify user cannot modify another user's tasks via chatbot
- [X] [TASK-137] [P2] [ALL] Performance test: Measure chat endpoint response time (target <3s p95)
- [X] [TASK-138] [P2] [ALL] Performance test: Verify 50-message conversation history loads efficiently
- [X] [TASK-139] [P3] [ALL] Validate all success criteria from spec.md against implementation

---

## Phase 9: Documentation & Deployment

**Goal**: Document setup, usage, and deploy to production.

**Dependencies**: All testing complete (Phase 8)

**Acceptance Criteria**:
- README updated with Phase 3 setup instructions
- Environment variables documented
- Deployment successful with health checks passing

### Tasks

- [X] [TASK-140] [P2] [ALL] Update main README.md with Phase 3 features and chatbot usage examples
- [X] [TASK-141] [P2] [ALL] Document COHERE_API_KEY setup in environment setup guide
- [X] [TASK-142] [P2] [ALL] Create chatbot user guide with example commands (docs/chatbot-guide.md)
- [X] [TASK-143] [P3] [ALL] Document MCP tool schemas and usage for future extension (docs/mcp-tools.md)
- [ ] [TASK-144] [P2] [ALL] Deploy database migrations to production (`alembic upgrade head`)
- [ ] [TASK-145] [P2] [ALL] Deploy backend with COHERE_API_KEY configured in production environment
- [ ] [TASK-146] [P2] [ALL] Deploy frontend with chat UI enabled
- [ ] [TASK-147] [P2] [ALL] Verify chat endpoint responds correctly in production (manual smoke test)
- [ ] [TASK-148] [P2] [ALL] Monitor Cohere API usage and costs for first 24 hours
- [ ] [TASK-149] [P3] [ALL] Set up monitoring alerts for chat endpoint errors (>5% error rate)
- [ ] [TASK-150] [P3] [ALL] Set up monitoring alerts for database conversation/message table growth

---

## Summary Statistics

### Total Tasks: 150

**By Priority**:
- **P1 (Critical)**: 59 tasks
- **P2 (Important)**: 55 tasks
- **P3 (Enhancement)**: 36 tasks

**By User Story**:
- **US1 (Task Creation)**: 13 tasks
- **US2 (Task Querying)**: 9 tasks
- **US3 (Task Completion)**: 7 tasks
- **US4 (Task Updates)**: 5 tasks
- **US5 (Task Deletion)**: 5 tasks
- **US6 (Conversation Persistence)**: 16 tasks
- **ALL (Foundation/Infrastructure)**: 95 tasks

**By Phase**:
- **Phase 0 (Setup)**: 10 tasks
- **Phase 1 (Services)**: 8 tasks
- **Phase 2 (MCP Tools)**: 15 tasks
- **Phase 3 (Cohere/LLM)**: 9 tasks
- **Phase 4 (Agents)**: 19 tasks
- **Phase 5 (Chat API)**: 18 tasks
- **Phase 6 (Frontend)**: 19 tasks
- **Phase 7 (Polish)**: 11 tasks
- **Phase 8 (Testing)**: 30 tasks
- **Phase 9 (Deployment)**: 11 tasks

### Recommended Execution Order

**MVP Scope** (P1 tasks for basic functionality):
1. Phase 0: Setup (TASK-001 through TASK-010)
2. Phase 2: MCP Tools for US1, US2 (TASK-019 through TASK-022, TASK-026)
3. Phase 3: Cohere Client (TASK-034 through TASK-038)
4. Phase 4: Agents for US1, US2 (TASK-043 through TASK-048, TASK-052 through TASK-055)
5. Phase 1: Conversation Services (TASK-011 through TASK-016)
6. Phase 5: Chat API (TASK-062 through TASK-073, TASK-077)
7. Phase 6: Frontend (TASK-080 through TASK-091)
8. Phase 8: Core Testing (TASK-110 through TASK-115, TASK-135, TASK-136)

**Total MVP Tasks**: 59 P1 tasks

**Full Feature Scope** (P1 + P2):
- Add Phase 2 US3 tools (TASK-023)
- Add Phase 4 US3-US5 agents (TASK-049 through TASK-051, TASK-056)
- Add Phase 5 error handling (TASK-074 through TASK-076)
- Add Phase 6 polish (TASK-092 through TASK-094)
- Add Phase 7 UX enhancements (TASK-099 through TASK-105)
- Add Phase 8 extended testing (TASK-116 through TASK-138)
- Add Phase 9 deployment (TASK-140, TASK-141, TASK-144 through TASK-148)

**Total Full Feature Tasks**: 114 (P1 + P2)

**Polish & Hardening** (P3):
- Add all unit tests
- Add accessibility and mobile support
- Add monitoring and alerting
- Complete documentation

**Total All Tasks**: 150

### Parallel Execution Opportunities

**Phase 0**: Sequential (setup must complete first)

**Phase 1 & 2**: Can run in parallel (services and tools independent)

**Phase 3**: Can run in parallel with Phase 1/2

**Phase 4**: Sub-agents (TASK-043 through TASK-051) can be built in parallel after BaseAgent

**Phase 5**: Sequential (depends on Phase 1 + Phase 4)

**Phase 6**: Can start after TASK-077 (endpoint registered) - frontend and backend can be developed/tested in parallel

**Phase 7 & 8**: Can overlap (polish while testing proceeds)

**Estimated Timeline**:
- MVP (P1 only): 59 tasks
- Full Feature (P1+P2): 114 tasks
- Complete (P1+P2+P3): 150 tasks

### Critical Path Dependencies

```
Phase 0 (Setup)
  ├─→ Phase 1 (Services) ──┐
  ├─→ Phase 2 (MCP Tools) ─┼─→ Phase 4 (Agents) ──┐
  └─→ Phase 3 (Cohere) ────┘                      │
                                                   ├─→ Phase 5 (Chat API) ─→ Phase 6 (Frontend) ─→ Phase 8 (Testing) ─→ Phase 9 (Deploy)
                                                   │
                                                   └─→ Phase 7 (Polish) ────┘
```

---

**Tasks Document Completed**: 2026-01-14
**Next Step**: Begin implementation with Phase 0 (TASK-001 through TASK-010)
