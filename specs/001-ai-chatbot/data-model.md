# Data Model: AI Chatbot Integration

**Feature**: 001-ai-chatbot
**Date**: 2026-01-13
**Purpose**: Define database schema for conversation persistence and AI system data

## Overview

Phase 3 adds two new database entities (Conversation, Message) while reusing existing entities (User, Task). All new entities follow SQLModel ORM patterns consistent with Phase 2.

## Entity Relationships

```
User (existing)
  │
  ├──< Task (existing, unchanged)
  │
  └──< Conversation (new)
         └──< Message (new)
```

## Existing Entities (Reused, No Changes)

### User
**Purpose**: Represents authenticated user account
**Source**: `backend/src/models/user.py`
**Usage**: FK reference for Conversation ownership

**Fields**:
- `id`: Integer (PK, auto-increment)
- `email`: String (unique, indexed)
- `hashed_password`: String
- `created_at`: Timestamp
- `updated_at`: Timestamp

**No Changes Required**: Existing User model is sufficient for Phase 3

---

### Task
**Purpose**: Represents todo item owned by user
**Source**: `backend/src/models/task.py`
**Usage**: MCP tools operate on this existing table

**Fields**:
- `id`: Integer (PK, auto-increment)
- `title`: String(200) [not null]
- `description`: Text(2000) [nullable]
- `is_completed`: Boolean [default: false]
- `user_id`: Integer (FK → User.id, indexed)
- `created_at`: Timestamp
- `updated_at`: Timestamp

**No Changes Required**: Existing Task model is sufficient for Phase 3

**Validation Rules** (enforced by existing service layer):
- Title must not be empty (FR-004)
- User can only access own tasks (FR-011)
- Task operations require JWT authentication (FR-002, FR-038)

---

## New Entities (Phase 3)

### Conversation
**Purpose**: Groups messages into a conversation session between user and AI assistant
**Spec Reference**: Key Entities section, FR-004, FR-005, FR-006

**Fields**:
| Field | Type | Constraints | Purpose |
|-------|------|-------------|---------|
| `id` | Integer | PK, auto-increment | Unique conversation identifier |
| `user_id` | Integer | FK → User.id, NOT NULL, indexed | Conversation owner |
| `created_at` | Timestamp | NOT NULL, default=now() | When conversation started |
| `updated_at` | Timestamp | NOT NULL, on update | When last message added |

**Indexes**:
- Primary key on `id`
- Index on `user_id` for efficient user conversation lookup
- Index on `updated_at` for recent conversation queries

**Relationships**:
- Belongs to one User (FK: user_id)
- Has many Messages (1:N relationship)

**Validation Rules**:
- User can only access own conversations (enforced by chat API)
- Conversation ID required for continuing existing conversation (FR-006)
- New conversation created when conversation_id omitted (FR-006)

**SQLModel Implementation**:
```python
from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel, Relationship

class Conversation(SQLModel, table=True):
    """Conversation session between user and AI assistant.

    Per FR-005: Server reconstructs conversation history from database (stateless).
    Per FR-006: Supports creating new conversations and continuing existing ones.
    """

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
        sa_column_kwargs={"onupdate": lambda: datetime.now(timezone.utc)},
    )

    # Relationship (optional, for ORM queries)
    # messages: list["Message"] = Relationship(back_populates="conversation")
```

---

### Message
**Purpose**: Represents a single message (user or assistant) within a conversation
**Spec Reference**: Key Entities section, FR-004, FR-005, FR-027, FR-028

**Fields**:
| Field | Type | Constraints | Purpose |
|-------|------|-------------|---------|
| `id` | Integer | PK, auto-increment | Unique message identifier |
| `conversation_id` | Integer | FK → Conversation.id, NOT NULL, indexed | Parent conversation |
| `role` | String(20) | NOT NULL, enum: ['user', 'assistant'] | Message sender |
| `content` | Text | NOT NULL | Message text content |
| `metadata` | JSONB | NULL | Tool calls, errors (optional) |
| `created_at` | Timestamp | NOT NULL, indexed, default=now() | When message sent |

**Indexes**:
- Primary key on `id`
- Index on `(conversation_id, created_at)` for efficient history retrieval in chronological order
- Optional: GIN index on `metadata` if tool call querying needed (future optimization)

**Relationships**:
- Belongs to one Conversation (FK: conversation_id)

**Validation Rules**:
- Role must be either "user" or "assistant" (enum constraint)
- Content must not be empty
- Messages are append-only (never updated or deleted during active conversation)
- Metadata stores structured data as JSON (tool calls, error details)

**Metadata Schema** (JSON structure):
```json
{
  "tool_calls": [
    {
      "tool": "add_task",
      "input": {"user_id": 1, "title": "buy groceries"},
      "result": {"success": true, "task_id": 42}
    }
  ],
  "error": null,  // Error details if message represents error state
  "model": "command-r-plus"  // Cohere model version for debugging
}
```

**SQLModel Implementation**:
```python
from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel, Column, JSON
from sqlalchemy.dialects.postgresql import JSONB

class Message(SQLModel, table=True):
    """Single message in a conversation (user or assistant).

    Per FR-004: All conversation messages persisted to database.
    Per FR-027, FR-028: Assistant messages contain confirmations and responses.
    """

    __tablename__ = "message"

    id: Optional[int] = Field(default=None, primary_key=True)
    conversation_id: int = Field(
        foreign_key="conversation.id",
        nullable=False,
        index=True
    )
    role: str = Field(max_length=20, nullable=False)  # "user" or "assistant"
    content: str = Field(sa_column=Column("content", Text, nullable=False))
    metadata: Optional[dict] = Field(
        default=None,
        sa_column=Column("metadata", JSONB, nullable=True)
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True  # Indexed for chronological queries
    )

    # Relationship (optional, for ORM queries)
    # conversation: Optional[Conversation] = Relationship(back_populates="messages")
```

---

## Database Migration Strategy

### Migration Script Requirements

**Add Tables**:
1. `conversation` table with fields as specified
2. `message` table with fields as specified

**Add Foreign Keys**:
- `conversation.user_id` → `user.id` (ON DELETE CASCADE)
- `message.conversation_id` → `conversation.id` (ON DELETE CASCADE)

**Add Indexes**:
- `conversation.user_id` (btree)
- `conversation.updated_at` (btree)
- `message.conversation_id` (btree)
- `message.created_at` (btree)
- Composite: `(message.conversation_id, message.created_at)` (btree)

**No Changes to Existing Tables**:
- `user` table unchanged
- `task` table unchanged

### Alembic Migration Example

```python
"""Add conversation and message tables for AI chatbot

Revision ID: [auto-generated]
Revises: [previous-revision]
Create Date: 2026-01-13
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # Create conversation table
    op.create_table(
        'conversation',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE')
    )
    op.create_index('ix_conversation_user_id', 'conversation', ['user_id'])
    op.create_index('ix_conversation_updated_at', 'conversation', ['updated_at'])

    # Create message table
    op.create_table(
        'message',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('conversation_id', sa.Integer(), nullable=False),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('metadata', postgresql.JSONB(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.ForeignKeyConstraint(
            ['conversation_id'],
            ['conversation.id'],
            ondelete='CASCADE'
        )
    )
    op.create_index('ix_message_conversation_id', 'message', ['conversation_id'])
    op.create_index('ix_message_created_at', 'message', ['created_at'])
    op.create_index(
        'ix_message_conversation_created',
        'message',
        ['conversation_id', 'created_at']
    )

    # Optional: Add CHECK constraint for role enum
    op.create_check_constraint(
        'ck_message_role',
        'message',
        sa.column('role').in_(['user', 'assistant'])
    )

def downgrade():
    op.drop_table('message')
    op.drop_table('conversation')
```

---

## Query Patterns

### Load Conversation History (Most Common)

**Purpose**: Reconstruct conversation for stateless agent execution

```python
from sqlmodel import Session, select

def load_conversation_history(
    session: Session,
    conversation_id: int,
    user_id: int,
    limit: int = 50
) -> list[Message]:
    """Load recent messages for a conversation.

    Per FR-005: Reconstruct conversation history from database.

    Args:
        session: Database session
        conversation_id: Conversation to load
        user_id: Authenticated user (for ownership validation)
        limit: Max messages to load (default 50)

    Returns:
        List of messages in chronological order
    """
    # Verify conversation belongs to user
    conv_statement = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    )
    conversation = session.exec(conv_statement).first()
    if not conversation:
        return []

    # Load recent messages (DESC order, then reverse)
    msg_statement = (
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at.desc())
        .limit(limit)
    )
    messages = session.exec(msg_statement).all()
    return list(reversed(messages))  # Return chronological order
```

### Create New Conversation

```python
def create_conversation(session: Session, user_id: int) -> Conversation:
    """Create new conversation for user.

    Per FR-006: Support creating new conversations.

    Args:
        session: Database session
        user_id: Authenticated user ID from JWT

    Returns:
        New conversation instance
    """
    now = datetime.now(timezone.utc)
    conversation = Conversation(
        user_id=user_id,
        created_at=now,
        updated_at=now
    )
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation
```

### Store Message

```python
def store_message(
    session: Session,
    conversation_id: int,
    role: str,
    content: str,
    metadata: dict | None = None
) -> Message:
    """Store user or assistant message.

    Per FR-004: Persist all conversation messages.

    Args:
        session: Database session
        conversation_id: Parent conversation
        role: "user" or "assistant"
        content: Message text
        metadata: Optional tool calls, errors

    Returns:
        Stored message instance
    """
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        metadata=metadata,
        created_at=datetime.now(timezone.utc)
    )
    session.add(message)

    # Update conversation updated_at
    conv_statement = select(Conversation).where(
        Conversation.id == conversation_id
    )
    conversation = session.exec(conv_statement).first()
    if conversation:
        conversation.updated_at = datetime.now(timezone.utc)
        session.add(conversation)

    session.commit()
    session.refresh(message)
    return message
```

### List User Conversations

```python
def list_user_conversations(
    session: Session,
    user_id: int,
    limit: int = 20
) -> list[Conversation]:
    """List recent conversations for user.

    Args:
        session: Database session
        user_id: Authenticated user ID
        limit: Max conversations to return

    Returns:
        List of conversations ordered by recent activity
    """
    statement = (
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
    )
    return list(session.exec(statement).all())
```

---

## Data Retention and Cleanup (Future Consideration)

**Current Approach**: Unbounded conversation growth (Phase 3)
**Future Strategy** (deferred to future phase):
- Archive conversations older than N days
- Soft delete with `deleted_at` timestamp
- Conversation pruning triggered by monitoring alerts
- User-initiated conversation deletion

**Rationale for Deferral**: Phase 3 focuses on core functionality. Monitoring will inform retention policy based on actual usage patterns.

---

## Summary

### New Tables: 2
- `conversation`: Groups messages into sessions
- `message`: Stores individual messages (user + assistant)

### Existing Tables: 2 (reused, unchanged)
- `user`: FK reference for conversation ownership
- `task`: MCP tool target for task operations

### Total Indexes: 6 new indexes
- `conversation.user_id`
- `conversation.updated_at`
- `message.conversation_id`
- `message.created_at`
- `(message.conversation_id, message.created_at)` composite

### Foreign Keys: 2
- `conversation.user_id` → `user.id` (CASCADE)
- `message.conversation_id` → `conversation.id` (CASCADE)

### Storage Considerations
- Message content: TEXT type (unlimited length, but typically < 10KB per message)
- Metadata: JSONB (typically < 5KB per message with tool calls)
- Estimated storage: ~15KB per message average
- 1000 messages = ~15MB
- Growth rate depends on user adoption and conversation length

---

**Data Model Completed**: 2026-01-13
**Next Phase**: Create API contracts
