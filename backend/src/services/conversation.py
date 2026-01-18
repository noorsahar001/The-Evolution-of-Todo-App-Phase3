"""Conversation service for managing chat sessions.

Per FR-005: Server reconstructs conversation history from database (stateless).
Per FR-006: Supports creating new conversations and continuing existing ones.
"""

from datetime import datetime, timezone
from sqlmodel import Session, select
from typing import Optional

from ..models.conversation import Conversation


def create_conversation(session: Session, user_id: int) -> Conversation:
    """Create new conversation for user.

    Args:
        session: Database session
        user_id: Authenticated user ID from JWT

    Returns:
        New conversation instance with ID populated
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


def get_conversation(
    session: Session,
    conversation_id: int,
    user_id: int
) -> Optional[Conversation]:
    """Get conversation with ownership validation.

    Args:
        session: Database session
        conversation_id: Conversation to retrieve
        user_id: Authenticated user (for ownership validation)

    Returns:
        Conversation instance if found and owned by user, None otherwise
    """
    statement = select(Conversation).where(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    )
    return session.exec(statement).first()


def list_user_conversations(
    session: Session,
    user_id: int,
    limit: int = 20
) -> list[Conversation]:
    """List recent conversations for user.

    Args:
        session: Database session
        user_id: Authenticated user ID
        limit: Max conversations to return (default 20)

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
