---
id: 001
title: AI Chatbot Phase 3 Specification
stage: spec
date: 2026-01-13
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-ai-chatbot
branch: 001-ai-chatbot
user: system
command: /sp.specify
labels: ["phase-3", "ai-chatbot", "specification", "cohere-api", "mcp-tools", "agents"]
links:
  spec: specs/001-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-ai-chatbot/spec.md
 - specs/001-ai-chatbot/checklists/requirements.md
 - history/prompts/001-ai-chatbot/001-ai-chatbot-phase3-specification.spec.prompt.md
tests:
 - Specification quality validation checklist (all items passed)
---

## Prompt

         Specify Phase 3 of the Full-Stack Todo Application.

This phase adds an AI-powered conversational chatbot that integrates directly into
the existing Todo Web Application backend and frontend.

────────────────────────────────────────
SYSTEM SCOPE
────────────────────────────────────────

The AI chatbot is an extension of the existing system, not a replacement.

- Existing FastAPI backend, database models, authentication, and task logic
  must remain unchanged.
- The chatbot must reuse existing task APIs and database tables.
- The chatbot must behave exactly like the web UI, but via natural language.

────────────────────────────────────────
AI EXECUTION MODEL
────────────────────────────────────────

- Agent architecture follows OpenAI Agents SDK concepts:
  - Agent
  - Runner
  - Tools
  - Stateless execution

- The LLM provider is Cohere API.
- OpenAI Agents SDK abstractions are used with Cohere as the underlying model provider.
- Gemini must NOT be used.

The system must:
- Replace Gemini/OpenAI models with Cohere-compatible chat completion calls
- Preserve the Agent → Tool → Result execution flow

────────────────────────────────────────
AGENT DEFINITIONS
────────────────────────────────────────

1. TodoManagerAgent
   - Primary routing agent
   - Determines user intent from natural language
   - Delegates to the appropriate agent or sub-agent
   - Never performs database actions directly
2. TaskQueryAgent
   - Handles listing tasks
   - Supports filters: all, pending, completed
   - Uses MCP tool: list_tasks

3. TaskActionAgent
   - Handles task completion, update, and deletion
   - Uses MCP tools:
     - complete_task
     - update_task
     - delete_task

4. AddTaskSubAgent
   - Handles task creation only
   - Extracts title and optional description
   - Uses MCP tool: add_task

All agents:
- Are stateless
- Must operate through MCP tools
- Must pass authenticated user_id

────────────────────────────────────────
MCP TOOL INTERACTION
────────────────────────────────────────

The MCP server exposes the following tools:

- add_task
- list_tasks
- update_task
- complete_task
- delete_task

Rules:
- Agents must never assume task state
- Agents must always call tools to retrieve or modify data
- Tool outputs are the single source of truth
- Tool chaining is allowed when required

────────────────────────────────────────
CHAT API BEHAVIOR
────────────────────────────────────────

Endpoint:
POST /api/{user_id}/chat

Request:
- conversation_id (optional)
- message (required)
Response:
- conversation_id
- assistant response
- list of tool calls (if any)

Conversation Flow:
1. Receive user message
2. Load conversation history from database
3. Append new user message
4. Run agent using Cohere-based model
5. Invoke MCP tools if required
6. Store assistant response
7. Return response to frontend

The server must hold NO in-memory state.

────────────────────────────────────────
DATABASE RESPONSIBILITIES
────────────────────────────────────────

The chatbot must persist:
- Conversations
- Messages (user + assistant)
- Task state (via existing task tables)

Conversation history must be fully reconstructable after server restarts.

────────────────────────────────────────
FRONTEND INTEGRATION
────────────────────────────────────────

- The frontend will display a chatbot icon inside the existing Todo UI.
- Clicking the icon opens the ChatKit-based chat interface.
- ChatKit connects only to `/api/{user_id}/chat`.
- The chatbot UI must feel native to the existing application.

────────────────────────────────────────
NATURAL LANGUAGE EXPECTATIONS
────────────────────────────────────────

The chatbot must correctly handle:
- Task creation
- Task listing
- Task updates
- Task completion
- Task deletion

The chatbot must:
- Confirm every successful action
- Ask for clarification when input is ambiguous
- Respond politely and clearly

────────────────────────────────────────
ERROR HANDLING
────────────────────────────────────────

- Task not found → explain politely
- Invalid input → request clarification
- Tool failure → return safe user-facing message
- Errors must never crash the conversation

────────────────────────────────────────
DESIGN CONSTRAINTS
────────────────────────────────────────

- Tool-first reasoning
- Stateless execution
- Cohere API only for language generation
- No Gemini usage
- No direct database access by agents
- Must remain compatible with Phase 4 and Phase 5 expansion

This specification must be followed strictly when implementing Phase 3.

## Response snapshot

Created comprehensive specification for AI-Powered Todo Chatbot (Phase 3) with the following structure:

**Branch**: `001-ai-chatbot` (created)
**Spec File**: `specs/001-ai-chatbot/spec.md`

### User Stories (6 prioritized stories):
- P1: Natural Language Task Creation - Core MVP functionality
- P1: Conversational Task Querying - Essential visibility
- P2: Natural Language Task Completion - Key workflow
- P2: Persistent Conversation Context - Constitutional requirement
- P3: Conversational Task Updates - Enhancement feature
- P3: Natural Language Task Deletion - Maintenance feature

### Requirements Coverage:
- 44 Functional Requirements organized across 7 domains:
  - Core Chat Functionality (FR-001 to FR-006)
  - Agent Architecture (FR-007 to FR-012)
  - MCP Tool Implementation (FR-013 to FR-019)
  - Natural Language Understanding (FR-020 to FR-026)
  - Response Behavior (FR-027 to FR-032)
  - Integration Requirements (FR-033 to FR-037)
  - Security Requirements (FR-038 to FR-044)

### Key Entities:
- Conversation (new)
- Message (new)
- Task (existing, reused)
- User (existing, reused)

### Success Criteria:
12 measurable, technology-agnostic outcomes including:
- Task creation under 10 seconds
- 95% success rate for operations
- 100% conversation persistence reliability
- 3-second response time
- Zero cross-user data leaks

### Additional Sections:
- 12 documented assumptions with rationale
- External and internal dependencies clearly identified
- Technical, business, compliance, and performance constraints
- 16 explicitly out-of-scope items
- 8 identified risks with impact assessment and mitigation

### Quality Validation:
Created `checklists/requirements.md` - all items passed:
- ✅ No implementation details
- ✅ Technology-agnostic success criteria
- ✅ Testable and unambiguous requirements
- ✅ No [NEEDS CLARIFICATION] markers
- ✅ Clear scope boundaries
- ✅ All mandatory sections complete

## Outcome

- ✅ Impact: Comprehensive specification for Phase 3 AI chatbot integration created with full constitutional compliance
- 🧪 Tests: Quality validation checklist passed all items (content quality, requirement completeness, feature readiness)
- 📁 Files: Created spec.md (450 lines), requirements.md checklist, this PHR
- 🔁 Next prompts: `/sp.plan` to design architecture, or `/sp.clarify` for stakeholder input (optional given comprehensive assumptions)
- 🧠 Reflection: Specification successfully balances detail with abstraction. No implementation details while maintaining testability. Constitutional requirements (stateless, tool-first, user isolation) embedded in functional requirements. Assumptions documented to guide planning decisions.

## Evaluation notes (flywheel)

- Failure modes observed: None - specification workflow completed successfully without errors or clarification needs
- Graders run and results (PASS/FAIL): Quality checklist PASS (all validation items passed on first attempt)
- Prompt variant (if applicable): Standard `/sp.specify` workflow with comprehensive feature description
- Next experiment (smallest change to try): Consider automated placeholder detection to reduce manual quality validation in future specs
