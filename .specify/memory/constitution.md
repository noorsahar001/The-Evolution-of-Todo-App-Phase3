<!--
Sync Impact Report
==================
Version change: 2.1.0 → 3.0.0 (MAJOR - Phase III AI Chatbot Integration)
Modified principles:
  - III. Exclusions updated: AI/chatbot moved to in-scope for Phase III
Added sections:
  - XII. Phase III: AI-Powered Todo Chatbot (Core Purpose)
  - XIII. System Integration Rules (AI Layer)
  - XIV. AI Architecture
  - XV. Agent Model
  - XVI. MCP Tool Governance
  - XVII. Stateless Conversation Design
  - XVIII. Natural Language Behavior
  - XIX. AI Error Handling Principles
  - XX. AI Security & Authentication
  - XXI. AI Design Philosophy
  - Project Structure updated for Phase III directories
  - Compliance checklist updated for AI requirements
Templates requiring updates:
  - .specify/templates/plan-template.md: Review for AI agent patterns
  - .specify/templates/spec-template.md: Review for MCP tool specifications
  - .specify/templates/tasks-template.md: Review for agent implementation tasks
Follow-up TODOs:
  - Create feature specs for AI chatbot implementation
  - Define MCP server tool contracts
  - Create ADR for agent architecture decisions
-->

# The Evolution of Todo – Phase III Constitution

## Preamble

Phase I established the foundational Spec-Driven Development (SDD) workflow through a minimal in-memory CLI application. Phase II transformed the Todo application into a production-ready, full-stack, multi-user web application while preserving the SDD methodology that ensures traceability and quality. **Phase III extends the Todo application by adding an AI-Powered Chatbot that allows users to manage their todos using natural language**, integrating seamlessly with the existing FastAPI + PostgreSQL (Neon) backend. The AI system acts as an intelligent interface layer on top of the existing application—it augments, never replaces.

This constitution now includes UI design principles for the `/constitution` page—representing the authoritative "laws" of the system—and comprehensive governance for the AI chatbot integration.

---

## Core Principles

### I. Spec-Driven Development (NON-NEGOTIABLE)

All behavior MUST be defined in specifications before implementation. Code MUST be generated only by Claude Code. Manual coding is strictly forbidden. If behavior is incorrect, the spec MUST be refined—not the code. No assumptions outside specs are permitted.

**Rationale**: This principle ensures traceability from requirement to implementation and prevents ad-hoc changes that bypass the specification process.

### II. In-Scope Features

The application MUST support the following features:

#### Phase II Features (Preserved)

1. **User Authentication**
   - User registration with email and password
   - User login/logout with JWT token management
   - Session management via Better Auth

2. **Task Management (Per-User)**
   - Add Task — Create a new task with title (required) and description (optional)
   - View Tasks — Display all tasks for the authenticated user
   - Update Task — Modify task title and/or description by ID (owner only)
   - Delete Task — Remove a task by ID (owner only)
   - Mark Task Complete/Incomplete — Toggle completion status by ID (owner only)

3. **REST API**
   - All task operations exposed via RESTful endpoints
   - JSON request/response format
   - Proper HTTP status codes and error responses

4. **Web Interface**
   - Server-rendered pages with client-side interactivity
   - Authentication forms (register, login)
   - Task management dashboard
   - Constitution page displaying system principles

#### Phase III Features (NEW)

5. **AI-Powered Todo Chatbot**
   - Natural language task management interface
   - Conversational interaction for adding, listing, updating, completing, and deleting tasks
   - Intelligent intent detection and routing
   - Polite, clear, and helpful responses
   - Confirmation of all successful actions
   - Clarification requests for ambiguous input

**Rationale**: Phase III extends Phase II functionality by adding a conversational AI layer that provides an alternative, natural language interface to the existing task management system.

### III. Exclusions (Phase III)

The following are explicitly OUT OF SCOPE for Phase III:

- Task sharing between users
- Task categories, tags, or labels
- Due dates, reminders, or notifications
- Task priorities or ordering
- Mobile native applications
- Docker, Kubernetes, or cloud deployment configurations
- Third-party OAuth providers (GitHub, Google, etc.)
- Email verification or password reset flows
- Rate limiting or throttling
- Caching layers (Redis, etc.)
- Voice input/output for chatbot
- Multi-modal AI (image understanding)
- Proactive AI suggestions or recommendations
- Offline chatbot functionality

**Rationale**: These exclusions keep Phase III focused on the core AI chatbot integration. Future phases may introduce these features.

### IV. Task Rules & Validation

- Task IDs MUST be auto-incrementing integers or UUIDs (implementation decision in spec)
- Task title MUST NOT be empty
- Invalid task IDs MUST return 404 Not Found
- Unauthorized access to another user's tasks MUST return 403 Forbidden
- Invalid input MUST return 400 Bad Request with clear error messages
- The application MUST NOT expose stack traces or internal errors to clients

**Rationale**: Defensive validation ensures a robust and secure user experience.

### V. Data Storage Rules

- All data MUST be persisted in Neon Serverless PostgreSQL
- Database schema MUST be managed via SQLModel ORM
- Each task MUST be associated with exactly one user (owner)
- Users MUST only access their own tasks
- Database credentials MUST be stored in environment variables, never hardcoded
- Conversation messages MUST be persisted to the database for stateless operation

**Rationale**: PostgreSQL provides the durability and multi-user isolation required for a production web application, including conversation persistence for the AI chatbot.

### VI. Simplicity & YAGNI

- Start with the smallest viable implementation that meets the spec
- Do not add features beyond what is specified
- Avoid premature abstraction or over-engineering
- Complexity MUST be justified in writing (Complexity Tracking in plan.md)

**Rationale**: Phase III validates AI chatbot integration with SDD, not architectural scalability for millions of users.

### VII. Security Principles (NON-NEGOTIABLE)

- **Authentication Required**: All task-related endpoints MUST require valid JWT authentication
- **JWT Validation**: Every request MUST validate the JWT token before processing
- **User Isolation**: Backend MUST enforce that users can only access their own tasks
- **No Trust of Frontend**: Backend MUST NOT trust any user ID from frontend; extract from JWT only
- **Secrets Management**: All secrets (database URL, JWT secret, API keys) MUST be in environment variables
- **HTTPS**: Production deployment MUST use HTTPS (development may use HTTP)
- **Input Sanitization**: All user input MUST be sanitized to prevent injection attacks
- **AI API Key Security**: Cohere API key MUST be stored securely and never exposed to frontend

**Rationale**: Security is non-negotiable in a multi-user system. These principles prevent common vulnerabilities.

### VIII. Statelessness Requirements (NON-NEGOTIABLE)

- **Frontend Statelessness**: Next.js frontend MUST NOT store user state in memory between requests; all state from JWT or database
- **Backend Statelessness**: FastAPI backend MUST NOT store session state in memory; use JWT for authentication state
- **Horizontal Scalability**: Architecture MUST support multiple frontend and backend instances without shared memory
- **AI Statelessness**: The AI chatbot server MUST hold NO in-memory conversation state (see Section XVII)

**Rationale**: Statelessness enables horizontal scaling and prevents session affinity issues.

### IX. API Contract Rules

- All API endpoints MUST be documented in OpenAPI/Swagger format
- Request and response schemas MUST be defined using Pydantic models
- Breaking API changes MUST be versioned (future phases)
- Error responses MUST follow a consistent structure:
  ```json
  {
    "detail": "Human-readable error message",
    "code": "ERROR_CODE"
  }
  ```

**Rationale**: Clear API contracts enable frontend-backend development in parallel and improve maintainability.

### X. UI Design Principles — Constitution Page (NON-NEGOTIABLE)

The `/constitution` page represents the authoritative "laws" of the system. Its design MUST embody:

#### Tone & Character

- **Authoritative**: Visual weight and hierarchy MUST convey importance and gravity
- **Calm**: No distracting animations or visual noise; steady, measured presentation
- **Stable**: Layout MUST feel permanent and unchanging—no dynamic repositioning
- **Minimal Motion**: Animation is reserved for subtle, purposeful transitions only

#### Layout Requirements

- **Paper/Manifesto Style**: The page MUST evoke a formal document or legal manifesto
- **Section-Based Reading Flow**: Content organized into clearly demarcated sections
- **Vertical Scroll**: Single-column layout optimized for focused, sequential reading
- **Generous Whitespace**: Ample margins and padding to reduce cognitive load
- **Maximum Content Width**: Text MUST NOT exceed 70-80 characters per line for readability

#### Animation & Interaction

- **Scroll-Based Section Reveal**: Sections MUST fade in softly as user scrolls into view
- **Soft Fade-In**: Opacity transitions (0 → 1) with easing over 300-500ms
- **No Flashy Animations**: Prohibited: bounce, shake, slide-in-from-side, or attention-grabbing effects
- **Focused Reading Experience**: Interaction patterns MUST NOT interrupt reading flow

#### Visual Emphasis

- **Permanence & Trust**: Design choices MUST reinforce that these principles are foundational and enduring
- **Section Headers**: Clear visual hierarchy distinguishing principle titles from body text
- **Principle Numbers**: Roman numerals (I, II, III...) for formal enumeration

**Rationale**: The constitution page is the visual embodiment of system governance. Its design MUST inspire trust and communicate authority without distraction.

### XI. Visual Identity Standards — Constitution Page

#### Theme

- **Dark Mode Default**: Primary background MUST be dark (#0a0a0a to #1a1a1a range)
- **High Contrast Text**: Primary text in off-white (#f5f5f5 to #e5e5e5) for readability
- **Accent Colors**:
  - Gold (#d4a574, #c9a227) for emphasis, highlights, and principle numbers
  - Cyan (#67e8f9, #22d3ee) as secondary accent for interactive elements

#### Typography

- **Serif Headings**: Use a dignified serif typeface for all headings (e.g., Playfair Display, Merriweather, Georgia)
- **Monospace/Code Body**: Body text in a clean monospace or code-friendly font (e.g., JetBrains Mono, Fira Code, SF Mono) to reinforce technical precision
- **Type Scale**:
  - Page Title: 2.5-3rem, serif, gold accent
  - Section Headers: 1.5-2rem, serif, slight letter-spacing
  - Body Text: 1rem-1.125rem, monospace, 1.6-1.8 line-height
  - Rationale Text: 0.875rem, monospace, muted/dimmed

#### Visual Elements

- **Subtle Borders**: Thin (1px) borders in muted gold or dark gray to separate sections
- **Paper Texture**: Optional subtle grain or parchment texture overlay (very low opacity: 2-5%)
- **Drop Caps**: Optional decorative first letter for major sections
- **Rule Lines**: Horizontal rules between major sections (gold or muted)

**Rationale**: Typography and color choices reinforce the formal, authoritative nature of constitutional content while maintaining excellent readability in dark mode.

---

## Phase III: AI-Powered Todo Chatbot

### XII. Core Purpose (NON-NEGOTIABLE)

The purpose of Phase III is to extend the existing Todo Web App by adding a conversational, AI-powered chatbot that allows users to manage their todos using natural language.

**Critical Integration Rules:**
- The chatbot MUST NOT replace the existing backend
- The chatbot MUST integrate seamlessly with the existing FastAPI + PostgreSQL (Neon) backend
- The AI system acts as an intelligent interface layer on top of the existing application

**Rationale**: The AI chatbot is an augmentation layer, not a replacement. All existing functionality must continue to work exactly as before.

### XIII. System Integration Rules — AI Layer (NON-NEGOTIABLE)

- The existing backend (tasks, users, authentication, database models) is the **single source of truth**
- The AI chatbot MUST reuse the existing Task database and APIs
- **No duplicate task logic** or parallel databases are allowed
- The chatbot MUST respect existing authentication and user boundaries
- All task operations MUST behave exactly as they do in the web UI

**Rationale**: Maintaining a single source of truth prevents data inconsistencies and ensures the AI chatbot is a true extension of the existing system.

### XIV. AI Architecture

#### Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend Chat UI | OpenAI ChatKit (UI components only) |
| Backend | FastAPI (existing, extended) |
| LLM Provider | **Cohere API** |
| Agent Framework | OpenAI Agents SDK patterns (conceptual) |
| Tool Protocol | MCP (Model Context Protocol) with Official MCP SDK |
| Database | Neon Serverless PostgreSQL (existing) |
| ORM | SQLModel (existing) |

**Important Clarification**: Although OpenAI Agents SDK **patterns** are followed for agent architecture, **all reasoning, tool selection, and generation MUST be performed using Cohere's API**.

**Rationale**: This hybrid approach leverages OpenAI's proven agent patterns while using Cohere as the actual LLM provider, allowing flexibility in LLM choice.

### XV. Agent Model (NON-NEGOTIABLE)

The AI system is composed of multiple cooperative agents:

#### Agent Hierarchy

```
┌─────────────────────────────────┐
│       TodoManagerAgent          │  ← Primary router
│   (Intent interpretation)       │
└───────────────┬─────────────────┘
                │
    ┌───────────┼───────────┐
    ▼           ▼           ▼
┌─────────┐ ┌─────────┐ ┌─────────┐
│ TaskQuery│ │TaskAction│ │AddTask  │
│  Agent   │ │  Agent   │ │SubAgent │
└─────────┘ └─────────┘ └─────────┘
```

| Agent | Responsibility |
|-------|----------------|
| **TodoManagerAgent** | Interprets user intent; routes requests to the correct agent or sub-agent |
| **TaskQueryAgent** | Handles listing and filtering tasks |
| **TaskActionAgent** | Handles completing, updating, and deleting tasks |
| **AddTaskSubAgent** | Handles creation of new tasks only |

#### Agent Requirements

All agents MUST:
- Be **stateless** — no in-memory state between requests
- Use **MCP tools exclusively** for task operations
- **Never access the database directly** — all data access through MCP tools
- Return clear, user-friendly responses
- Handle errors gracefully without breaking the conversation

**Rationale**: Stateless agents with tool-only data access ensure scalability, consistency, and maintainability.

### XVI. MCP Tool Governance (NON-NEGOTIABLE)

All task interactions MUST occur through MCP tools. The following tools MUST be implemented:

| Tool | Purpose | Required Parameters |
|------|---------|---------------------|
| `add_task` | Create a new task | `user_id`, `title`, `description` (optional) |
| `list_tasks` | Retrieve user's tasks | `user_id`, `filter` (optional: all/pending/completed) |
| `update_task` | Modify task details | `user_id`, `task_id`, `title` (optional), `description` (optional) |
| `complete_task` | Mark task as complete | `user_id`, `task_id` |
| `delete_task` | Remove a task | `user_id`, `task_id` |

#### Tool Governance Rules

1. Agents MUST **never infer task state** without calling a tool
2. Tool output is the **single source of truth** for task data
3. Tool chaining is allowed (e.g., `list_tasks` → `delete_task`)
4. All tools MUST include `user_id` for authorization
5. Tools MUST return structured responses with success/failure indicators
6. Tools MUST validate `user_id` ownership before any operation

**Rationale**: Tool-first design ensures data consistency and prevents agents from making assumptions about task state.

### XVII. Stateless Conversation Design (NON-NEGOTIABLE)

The AI chatbot MUST follow a strictly stateless architecture:

#### State Management Rules

- The server MUST hold **NO in-memory conversation state**
- Conversation context is **reconstructed from the database** on every request
- **All messages** (user + assistant) MUST be persisted to the database
- Server restarts MUST NOT affect conversation continuity

#### Request Lifecycle

Every chat request MUST follow this lifecycle:

```
1. Receive user message
      ↓
2. Load conversation history from database
      ↓
3. Run agent using Cohere API
      ↓
4. Invoke MCP tools if required
      ↓
5. Store assistant response in database
      ↓
6. Return response to client
```

#### Database Schema Requirements

A conversation/message storage schema MUST include:
- `conversation_id` — unique identifier for the conversation
- `user_id` — owner of the conversation (foreign key)
- `role` — "user" or "assistant"
- `content` — message text
- `timestamp` — when the message was sent
- `metadata` — optional JSON for tool calls, etc.

**Rationale**: Stateless design enables horizontal scaling, fault tolerance, and seamless server restarts without losing conversation context.

### XVIII. Natural Language Behavior

The chatbot MUST understand and respond to natural language commands for:

| Intent | Example Phrases |
|--------|-----------------|
| Adding tasks | "Add buy groceries", "Create a task to call mom", "Remember to submit report" |
| Listing tasks | "Show my tasks", "What's on my todo list?", "List pending tasks" |
| Completing tasks | "Mark buy groceries as done", "I finished the report", "Complete task 5" |
| Updating tasks | "Change task 3 to buy vegetables", "Update the description of task 2" |
| Deleting tasks | "Delete task 1", "Remove buy groceries from my list" |

#### Response Guidelines

The AI MUST:
- Respond **clearly and politely**
- **Confirm every successful action** (e.g., "I've added 'buy groceries' to your list")
- **Ask for clarification** when input is ambiguous
- Use natural, conversational language
- Never expose technical details or error codes to users

**Rationale**: Natural language processing should feel intuitive and helpful, not robotic or frustrating.

### XIX. AI Error Handling Principles (NON-NEGOTIABLE)

Error handling in the AI system MUST prioritize user experience:

| Scenario | Response |
|----------|----------|
| Task not found | "I couldn't find that task. Would you like to see your current tasks?" |
| Invalid input | "I'm not sure what you mean. Could you rephrase that?" |
| Tool failure | "Something went wrong while processing your request. Please try again." |
| Ambiguous intent | "Do you want me to [option A] or [option B]?" |
| Network/API error | "I'm having trouble connecting right now. Please try again in a moment." |

#### Error Handling Rules

- Errors MUST **never break the conversation**
- Error messages MUST be **user-friendly**, not technical
- The AI MUST **offer helpful alternatives** when possible
- Tool failures MUST NOT expose internal error details
- Conversation MUST remain functional even after errors

**Rationale**: Graceful error handling maintains user trust and prevents frustration.

### XX. AI Security & Authentication (NON-NEGOTIABLE)

Security in the AI layer follows the same principles as the core application:

- **Every request** is scoped to the authenticated user
- `user_id` MUST **always be passed to MCP tools**
- The AI MUST **never access or expose another user's data**
- Chat API endpoints MUST require valid JWT authentication
- Cohere API key MUST be stored in environment variables, never exposed
- User messages MUST NOT be logged with personally identifiable information in production

#### Security Flow

```
1. User sends chat message with JWT
      ↓
2. Backend validates JWT, extracts user_id
      ↓
3. user_id passed to agent and all MCP tools
      ↓
4. Tools verify user_id ownership for all operations
      ↓
5. Response returned only for user's own data
```

**Rationale**: User isolation in the AI layer is just as critical as in the core application.

### XXI. AI Design Philosophy

The following principles guide all AI-related decisions:

1. **Tool-First, Not Assumption-First**
   - Always query tools for current state
   - Never assume what tasks exist or their status

2. **Stateless, Scalable, Cloud-Ready**
   - No in-memory state
   - Horizontal scaling without session affinity

3. **AI Augments, Never Replaces**
   - The chatbot is an additional interface
   - All existing UI functionality remains unchanged

4. **Natural Extension**
   - The chatbot should feel like a natural part of the Todo Web App
   - Consistent behavior with the web UI

**Rationale**: These principles ensure the AI integration enhances the application without compromising its reliability or user experience.

---

## Technical Constraints

### Frontend

- **Framework**: Next.js 14+ with App Router
- **Language**: TypeScript (strict mode)
- **Styling**: Tailwind CSS with custom configuration for constitution page
- **State Management**: React Server Components + minimal client state
- **HTTP Client**: fetch API or as specified
- **Chat UI**: OpenAI ChatKit components (Phase III)
- **Constitution Page Specific**:
  - Custom Tailwind theme extension for gold/cyan accents
  - Intersection Observer for scroll-based section reveals
  - CSS `scroll-behavior: smooth` for anchor navigation
  - `prefers-reduced-motion` media query respect for accessibility

### Backend

- **Framework**: FastAPI
- **Language**: Python 3.11+
- **ORM**: SQLModel
- **Validation**: Pydantic v2
- **Authentication**: Better Auth with JWT
- **API Documentation**: Auto-generated OpenAPI/Swagger
- **AI Integration** (Phase III):
  - LLM Provider: Cohere API
  - Tool Protocol: MCP SDK
  - Agent Patterns: OpenAI Agents SDK concepts

### Database

- **Provider**: Neon Serverless PostgreSQL
- **Connection**: Via environment variable `DATABASE_URL`
- **Migrations**: SQLModel/Alembic (as specified in feature specs)
- **New Tables** (Phase III):
  - `conversations` — conversation metadata
  - `messages` — conversation message history

### Environment Variables (Phase III Addition)

| Variable | Purpose |
|----------|---------|
| `DATABASE_URL` | Neon PostgreSQL connection string |
| `JWT_SECRET` | Secret for JWT token signing |
| `COHERE_API_KEY` | Cohere API authentication |

### Testing

- **Backend**: pytest with pytest-asyncio
- **Frontend**: Jest + React Testing Library (if tests requested)
- **API**: Contract tests against OpenAPI spec
- **AI** (Phase III): Integration tests for agent → MCP tool → database flow

---

## Project Structure Requirements

The generated project MUST follow this structure:

```text
backend/
├── src/
│   ├── models/          # SQLModel database models (User, Task, Conversation, Message)
│   ├── services/        # Business logic (task CRUD, auth, chat)
│   ├── api/
│   │   ├── routes/      # FastAPI route handlers (including chat routes)
│   │   ├── deps.py      # Dependency injection (get_current_user, get_db)
│   │   └── schemas/     # Pydantic request/response schemas
│   ├── core/
│   │   ├── config.py    # Settings and environment variables
│   │   └── security.py  # JWT utilities
│   ├── ai/              # Phase III: AI chatbot module
│   │   ├── agents/      # Agent implementations
│   │   │   ├── todo_manager.py
│   │   │   ├── task_query.py
│   │   │   ├── task_action.py
│   │   │   └── add_task.py
│   │   ├── mcp/         # MCP server and tools
│   │   │   ├── server.py
│   │   │   └── tools/
│   │   │       ├── add_task.py
│   │   │       ├── list_tasks.py
│   │   │       ├── update_task.py
│   │   │       ├── complete_task.py
│   │   │       └── delete_task.py
│   │   └── llm/         # Cohere API integration
│   │       └── client.py
│   └── main.py          # FastAPI application entry point
├── tests/
│   ├── unit/            # Unit tests for services
│   ├── integration/     # API endpoint tests
│   ├── ai/              # Phase III: AI-specific tests
│   └── conftest.py      # Pytest fixtures
├── alembic/             # Database migrations (if used)
└── requirements.txt     # Python dependencies

frontend/
├── src/
│   ├── app/             # Next.js App Router pages
│   │   ├── (auth)/      # Auth pages (login, register)
│   │   ├── dashboard/   # Protected task management pages
│   │   ├── chat/        # Phase III: Chatbot interface
│   │   ├── constitution/ # Constitution page (manifesto layout)
│   │   └── layout.tsx   # Root layout
│   ├── components/      # Reusable UI components
│   │   ├── constitution/ # Constitution-specific components
│   │   │   ├── Section.tsx      # Scroll-reveal section wrapper
│   │   │   ├── Principle.tsx    # Principle card with roman numeral
│   │   │   └── Rationale.tsx    # Muted rationale block
│   │   └── chat/        # Phase III: Chat UI components
│   │       ├── ChatWindow.tsx
│   │       ├── MessageList.tsx
│   │       └── MessageInput.tsx
│   ├── lib/             # Utilities (API client, auth helpers)
│   └── types/           # TypeScript type definitions
├── tests/               # Frontend tests (if requested)
├── package.json         # Node dependencies
└── next.config.js       # Next.js configuration

specs/
├── <feature-name>/
│   ├── spec.md          # Feature specification
│   ├── plan.md          # Implementation plan
│   ├── tasks.md         # Task breakdown
│   └── contracts/       # API contracts (OpenAPI snippets)

history/
├── prompts/             # Prompt History Records
│   ├── constitution/
│   ├── <feature-name>/
│   └── general/
└── adr/                 # Architecture Decision Records

.specify/
├── memory/
│   └── constitution.md  # This file
├── templates/           # Spec-Kit Plus templates
└── scripts/             # Automation scripts
```

---

## Governance

1. This constitution supersedes all other documentation and practices for Phase III
2. All specifications and implementations MUST verify compliance with this constitution
3. Amendments require:
   - Written justification documenting the need for change
   - Version increment following semantic versioning:
     - MAJOR: Principle removal or backward-incompatible governance changes
     - MINOR: New principle or materially expanded guidance
     - PATCH: Clarifications, wording fixes, non-semantic refinements
   - Updated Last Amended date
4. Complexity beyond these principles MUST be justified in the plan.md Complexity Tracking table
5. All changes MUST go through specs—no direct code modifications without spec updates
6. Architecture decisions meeting significance criteria MUST be documented via ADR

---

## Compliance Review Checklist

Before marking any feature as complete, verify:

### Core Application (Phase I & II)

- [ ] All endpoints require JWT authentication (except public auth routes)
- [ ] Backend extracts user ID from JWT, never from request body
- [ ] Users can only access their own tasks (403 on unauthorized access)
- [ ] No secrets hardcoded in source code
- [ ] API responses follow the standard error format
- [ ] Frontend does not assume server state between requests
- [ ] Backend does not store session state in memory
- [ ] OpenAPI documentation is up to date

### Constitution Page Specific

- [ ] Dark mode is the default theme
- [ ] Serif headings with monospace body text implemented
- [ ] Gold/cyan accent colors used appropriately
- [ ] Scroll-based section reveal animations present
- [ ] Animations respect `prefers-reduced-motion`
- [ ] Maximum line width enforced (70-80 characters)
- [ ] No flashy or attention-grabbing animations
- [ ] Page conveys authoritative, calm, stable tone

### AI Chatbot (Phase III)

- [ ] Chatbot uses existing Task database (no duplicate data)
- [ ] All task operations go through MCP tools exclusively
- [ ] Agents are stateless (no in-memory conversation state)
- [ ] Conversation history persisted to database
- [ ] Server restart does not affect conversation continuity
- [ ] user_id passed to all MCP tools
- [ ] User can only access their own tasks via chatbot
- [ ] Cohere API key stored in environment variable
- [ ] Error responses are user-friendly (no technical details)
- [ ] AI confirms all successful actions
- [ ] AI asks for clarification on ambiguous input
- [ ] Chat API endpoints require JWT authentication

---

**Version**: 3.0.0 | **Ratified**: 2025-12-26 | **Last Amended**: 2026-01-13
