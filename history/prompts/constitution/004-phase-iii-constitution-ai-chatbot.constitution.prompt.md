---
id: 004
title: Phase III Constitution - AI Chatbot Integration
stage: constitution
date: 2026-01-13
surface: agent
model: claude-opus-4-5-20251101
feature: phase-3-ai-chatbot
branch: main
user: system
command: constitution-definition
labels: ["phase-3", "ai-chatbot", "constitution", "mcp", "cohere", "agents"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
  - null
---

## Prompt

You are defining the constitution for Phase 3 of a Full-Stack Todo Application.

This phase introduces an AI-Powered Todo Chatbot that integrates directly into the
existing Full-Stack Todo Web Application built in Phase 1 and Phase 2.
────────────────────────────────────────
CORE PURPOSE
────────────────────────────────────────

The purpose of Phase 3 is to extend the existing Todo Web App by adding a conversational,
AI-powered chatbot that allows users to manage their todos using natural language.

The chatbot must NOT replace the existing backend.
It must integrate seamlessly with the existing FastAPI + PostgreSQL (Neon) backend.

The AI system acts as an intelligent interface layer on top of the existing application.
────────────────────────────────────────
SYSTEM INTEGRATION RULES
────────────────────────────────────────

- The existing backend (tasks, users, authentication, database models) is the single source of truth.
- The AI chatbot must reuse the existing Task database and APIs.
- No duplicate task logic or parallel databases are allowed.
- The chatbot must respect existing authentication and user boundaries.
- All task operations must behave exactly as they do in the web UI.
────────────────────────────────────────
AI ARCHITECTURE
────────────────────────────────────────

- Frontend: OpenAI ChatKit (UI only)
- Backend: FastAPI
- AI Framework:
  - Agent architecture follows OpenAI Agents SDK concepts
  - LLM provider is Cohere API
- MCP Server:
  - Uses Official MCP SDK
  - Exposes task operations as MCP tools
- Database:
  - Neon Serverless PostgreSQL
  - ORM: SQLModel

Although OpenAI Agents SDK patterns are followed, all reasoning,
tool selection, and generation must be performed using Cohere's API.

────────────────────────────────────────
AGENT MODEL
────────────────────────────────────────
The system is composed of multiple cooperative agents:

- TodoManagerAgent (Interprets user intent, Routes requests)
- TaskQueryAgent (Handles listing and filtering tasks)
- TaskActionAgent (Handles completing, updating, and deleting tasks)
- AddTaskSubAgent (Handles creation of new tasks only)

Agents must:
- Be stateless
- Use MCP tools exclusively for task operations
- Never access the database directly

────────────────────────────────────────
MCP TOOL GOVERNANCE
────────────────────────────────────────

All task interactions must occur through MCP tools:
- add_task
- list_tasks
- update_task
- complete_task
- delete_task

Rules:
- Agents must never infer task state without calling a tool
- Tool output is the single source of truth
- Tool chaining is allowed

────────────────────────────────────────
STATELESS CONVERSATION DESIGN
────────────────────────────────────────

- The server must hold NO in-memory conversation state
- Conversation context is reconstructed from the database on every request
- All messages (user + assistant) must be persisted
- Server restarts must not affect conversation continuity

Each request follows this lifecycle:
1. Receive user message
2. Load conversation history from database
3. Run agent using Cohere API
4. Invoke MCP tools if required
5. Store assistant response
6. Return response to client

────────────────────────────────────────
ADDITIONAL REQUIREMENTS
────────────────────────────────────────

- Natural Language Behavior for task operations
- Error Handling: Errors must never break the conversation
- Security: Every request scoped to authenticated user, user_id passed to all MCP tools
- Design Philosophy: Tool-first, Stateless, AI augments never replaces

ENVIRONMENT VARIABLE
COHERE_API_KEY=8xGz2ip35iqpf2XGQ1YZp83Vl0xyeaumahRd8BjB

This constitution must be followed strictly throughout Phase 3.

## Response snapshot

Updated `.specify/memory/constitution.md` from version 2.1.0 to 3.0.0 (MAJOR version increment) with comprehensive Phase III AI Chatbot integration specifications:

**New Sections Added (XII-XXI):**
- XII. Core Purpose (NON-NEGOTIABLE)
- XIII. System Integration Rules — AI Layer (NON-NEGOTIABLE)
- XIV. AI Architecture (Technology Stack table)
- XV. Agent Model (NON-NEGOTIABLE) with hierarchy diagram
- XVI. MCP Tool Governance (NON-NEGOTIABLE) with tool specifications
- XVII. Stateless Conversation Design (NON-NEGOTIABLE) with lifecycle diagram
- XVIII. Natural Language Behavior with intent examples
- XIX. AI Error Handling Principles (NON-NEGOTIABLE)
- XX. AI Security & Authentication (NON-NEGOTIABLE)
- XXI. AI Design Philosophy

**Updated Sections:**
- Preamble: Added Phase III context
- II. In-Scope Features: Added Phase III features
- III. Exclusions: Updated for Phase III scope
- V. Data Storage Rules: Added conversation persistence
- VII. Security Principles: Added AI API key security
- VIII. Statelessness Requirements: Added AI statelessness
- Technical Constraints: Added AI integration stack
- Project Structure: Added ai/ module and chat/ components
- Compliance Checklist: Added AI Chatbot section (12 items)

**Key Governance Decisions:**
- Cohere API as LLM provider (not OpenAI)
- MCP tools as single source of truth for task operations
- Stateless architecture with database-backed conversations
- Multi-agent system (TodoManager → TaskQuery/TaskAction/AddTask)

## Outcome

- ✅ Impact: MAJOR - Constitution upgraded to v3.0.0 with comprehensive AI chatbot governance
- 🧪 Tests: N/A - Constitution document, no tests required
- 📁 Files: 1 modified (.specify/memory/constitution.md)
- 🔁 Next prompts: Create feature specs for AI chatbot, Define MCP tool contracts, Create ADR for agent architecture
- 🧠 Reflection: Constitution successfully captures all Phase III requirements while preserving Phase II governance. The document provides clear, actionable guidance for implementing the AI chatbot integration.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): N/A - Constitution definition task
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Implement MCP tools spec to validate tool governance rules
