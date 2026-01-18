---
id: 002
title: AI Chatbot Implementation Plan
stage: plan
date: 2026-01-13
surface: agent
model: claude-sonnet-4-5-20250929
feature: 001-ai-chatbot
branch: 001-ai-chatbot
user: system
command: /sp.plan
labels: ["phase-3", "ai-chatbot", "planning", "architecture", "cohere-api", "mcp-tools", "agents"]
links:
  spec: specs/001-ai-chatbot/spec.md
  ticket: null
  adr: null
  pr: null
files:
 - specs/001-ai-chatbot/plan.md
 - specs/001-ai-chatbot/research.md
 - specs/001-ai-chatbot/data-model.md
 - specs/001-ai-chatbot/quickstart.md
 - specs/001-ai-chatbot/contracts/chat-api.yaml
 - specs/001-ai-chatbot/contracts/mcp-tools.md
 - history/prompts/001-ai-chatbot/002-ai-chatbot-implementation-plan.plan.prompt.md
tests:
 - Constitution Check (all gates passed)
 - Quality validation (all design artifacts completed)
---

## Prompt

     Create an execution plan for Phase 3 of the Full-Stack Todo Application.

Phase 3 adds an AI-powered conversational chatbot that integrates with the existing
Todo Web App backend and frontend.

────────────────────────────────────────
PLANNING GOALS
────────────────────────────────────────

- Integrate AI chatbot without breaking existing functionality
- Reuse existing backend, database, and authentication
- Implement stateless AI conversation using Cohere API
- Follow OpenAI Agents SDK execution patterns
- Expose task operations via MCP tools
- Connect chatbot UI to frontend using ChatKit

────────────────────────────────────────
HIGH-LEVEL EXECUTION PHASES
────────────────────────────────────────

Phase A — Preparation & Alignment
- Review existing Phase 2 backend structure
- Identify task APIs, models, and auth flow to reuse
- Confirm database models: Task, Conversation, Message
- Prepare environment variables for Cohere API

Phase B — MCP Server Implementation
- Create MCP server using Official MCP SDK
- Implement MCP tools:
  - add_task
  - list_tasks
  - update_task
  - complete_task
  - delete_task
- Ensure all tools interact with the existing database
- Enforce user scoping via user_id

Phase C — Agent System Setup
- Implement agent architecture using OpenAI Agents SDK patterns
- Replace Gemini/OpenAI models with Cohere-based model
- Create agents:
  - TodoManagerAgent
  - TaskQueryAgent
  - TaskActionAgent
  - AddTaskSubAgent
- Ensure agents are stateless and tool-driven

Phase D — Chat API Endpoint
- Implement `/api/{user_id}/chat` endpoint in FastAPI
- Fetch conversation history from database
- Store incoming user messages
- Run agent using Cohere API
- Capture tool calls and responses
- Store assistant responses
- Return structured response to frontend

Phase E — Frontend Chatbot Integration
- Add chatbot icon to existing Todo UI
- Integrate OpenAI ChatKit UI
- Connect ChatKit to backend chat endpoint
- Ensure UI feels native to the existing application

Phase F — Error Handling & UX Polish
- Add graceful error handling for:
  - Task not found
  - Invalid input
  - Tool failures
- Ensure friendly confirmations for all actions
- Ensure clarification prompts for ambiguous inputs

Phase G — Testing & Validation
- Test natural language flows:
  - Add task
  - List tasks (all, pending, completed)
  - Update task
  - Complete task
  - Delete task
- Test conversation persistence after server restart
- Test multi-turn conversations
- Verify user isolation and security

────────────────────────────────────────
DELIVERABLES
────────────────────────────────────────

- Working Cohere-powered AI Todo Chatbot
- MCP server with fully functional task tools
- Stateless chat endpoint integrated into backend
- Chatbot UI integrated into frontend
- Persistent conversations stored in database
- Clear and friendly user experience

────────────────────────────────────────
SUCCESS CRITERIA
────────────────────────────────────────

- Chatbot manages todos entirely via natural language
- No duplication of task logic
- Server remains stateless
- Cohere API fully replaces Gemini/OpenAI
- Chatbot feels like a natural extension of the Todo Web App
- System remains ready for Phase 4 & Phase 5

This plan must be followed strictly for Phase 3 implementation.

## Response snapshot

Created comprehensive implementation plan for Phase 3 AI Chatbot with complete architectural guidance:

**Branch**: `001-ai-chatbot` (already created from spec phase)
**Plan File**: `specs/001-ai-chatbot/plan.md` (940 lines)

### Phase 0: Research (Completed)

**Research Document** (`research.md`): Resolved 6 technical unknowns:
1. MCP SDK Integration → Official Python SDK with FastAPI pattern
2. Cohere API with Agents → Custom orchestration using Cohere SDK
3. Stateless Conversation Storage → PostgreSQL with 50-message limit
4. ChatKit Frontend Integration → React components with custom adapter
5. Error Handling Patterns → Multi-layer (tool/agent/endpoint) with user-friendly messages
6. Agent Delegation → Intent classification via Cohere NLU

**Key Architectural Decisions Documented**:
- Tool-first design (agents never access DB directly)
- Hierarchical agent pattern (TodoManager routes to specialized agents)
- 50-message conversation history limit per request
- Defense-in-depth security (validation at multiple layers)
- Custom agent implementation (no full OpenAI SDK dependency)

### Phase 1: Design & Contracts (Completed)

**Four Major Design Artifacts Created**:

1. **data-model.md**: Database schema for AI integration
   - Conversation model (new table)
   - Message model (new table)
   - Task/User models confirmed unchanged
   - Indexes and foreign keys defined
   - Alembic migration example provided

2. **contracts/chat-api.yaml**: OpenAPI 3.1 specification
   - POST `/api/{user_id}/chat` endpoint definition
   - Request/response schemas with full examples
   - Authentication requirements (JWT Bearer)
   - Error response formats (401, 403, 404, 422, 500)
   - Success scenarios with tool call examples

3. **contracts/mcp-tools.md**: Tool contracts for all 5 MCP tools
   - Input/output Pydantic schemas
   - Tool registration patterns
   - Error handling standards
   - Security validation guidelines
   - Testing considerations for each tool

4. **quickstart.md**: Developer implementation guide
   - Phase-by-phase setup instructions
   - Environment configuration steps
   - Code examples for every component
   - Manual testing checklist
   - Deployment checklist
   - Troubleshooting guide

### Plan Architecture Summary

**Technical Stack**:
- Backend: Python 3.11+, FastAPI, SQLModel, Cohere SDK, MCP SDK
- Frontend: TypeScript 5.2+, Next.js 14+, React 18, OpenAI ChatKit
- Database: Neon PostgreSQL (+2 new tables: Conversation, Message)

**Constitutional Compliance Verification**:
- ✅ Stateless architecture (FR-005)
- ✅ Tool-first design (FR-012)
- ✅ Single source of truth (FR-033)
- ✅ User isolation (FR-038, FR-039)
- ✅ Cohere API exclusively (FR-025)

**7 Implementation Phases Defined** (A → G):
- Phase A: Preparation & environment setup
- Phase B: MCP Server with 5 tools
- Phase C: Agent System (4 agents)
- Phase D: Chat API endpoint with persistence
- Phase E: Frontend ChatKit integration
- Phase F: Error handling & UX polish
- Phase G: Testing & validation

**4 Architectural Decision Points Documented**:
1. Agent hierarchy pattern (TodoManager → sub-agents)
2. Conversation history loading strategy (50-message limit)
3. MCP tool ownership validation (defense in depth)
4. Cohere vs. OpenAI Agents SDK (custom implementation)

**Comprehensive Testing Strategy**:
- Unit tests: MCP tools, conversation services, agent logic
- Integration tests: Chat API endpoint with database
- End-to-end tests: Frontend to database flows
- Security tests: User isolation validation
- Performance tests: Response time benchmarks

**Project Structure** (detailed directory tree):
- backend/src/ai/ (new module: agents/, mcp/, llm/)
- backend/src/models/ (+2 files: conversation.py, message.py)
- backend/src/services/ (+2 files: conversation.py, message.py)
- backend/src/api/routes/ (+1 file: chat.py)
- frontend/src/components/chat/ (new: ChatbotWidget, etc.)
- frontend/src/lib/ (+1 file: chat-api.ts)

### Risk Analysis

**4 Identified Risks with Mitigation**:
1. Cohere API reliability → Retry logic, fallback messages
2. Conversation history growth → 50-message limit, monitoring
3. NL understanding accuracy → Iterative prompt engineering
4. Agent prompt injection → Defense in depth validation

### Non-Functional Requirements

**Performance Targets**:
- Chat response time: < 3 seconds (p95)
- Conversation history load: < 100ms
- Cohere API latency: < 2 seconds
- Concurrent users: 50+

**Observability Strategy**:
- Logging: Request/response, tool calls, errors
- Metrics: Latency, API costs, error rates

## Outcome

- ✅ Impact: Complete implementation plan for Phase 3 AI chatbot with full architectural guidance, ready for task generation
- 🧪 Tests: Constitution Check (all gates GREEN), design validation (all artifacts complete)
- 📁 Files: plan.md (940 lines), research.md, data-model.md, quickstart.md, 2 contract files, this PHR
- 🔁 Next prompts: `/sp.tasks` to generate implementation tasks, then begin Phase A (environment setup)
- 🧠 Reflection: Plan provides comprehensive architectural guidance while preserving constitutional compliance. All design decisions documented with rationale. Research phase resolved technical unknowns. Contract documents provide clear implementation targets. Ready for granular task breakdown via `/sp.tasks`.

**Architectural Decisions Requiring ADR**:
- 📋 Agent hierarchy pattern (hierarchical vs. flat) - significant design choice
- 📋 Conversation history strategy (50-message limit vs. alternatives) - impacts scalability

**Agent Context Updated**: Ran `update-agent-context.ps1 -AgentType claude` to sync Phase 3 tech stack

## Evaluation notes (flywheel)

- Failure modes observed: None - planning workflow completed successfully, all phases documented, all design artifacts generated
- Graders run and results (PASS/FAIL): Constitution Check PASS (all gates GREEN), Design completeness PASS (4/4 artifacts complete)
- Prompt variant (if applicable): Standard `/sp.plan` workflow with comprehensive feature specification as input
- Next experiment (smallest change to try): Consider automated ADR detection during planning to reduce manual suggestion burden
