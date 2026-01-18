"""Message service for storing and retrieving conversation messages.

Per FR-004: All conversation messages persisted to database.
Per FR-005: Reconstruct conversation history from database.
"""

from datetime import datetime, timezone
from sqlmodel import Session, select
from typing import Optional

from ..models.message import Message
from ..models.conversation import Conversation


def store_message(
    session: Session,
    conversation_id: int,
    role: str,
    content: str,
    tool_metadata: Optional[dict] = None
) -> Message:
    """Store user or assistant message.

    Args:
        session: Database session
        conversation_id: Parent conversation
        role: "user" or "assistant"
        content: Message text
        tool_metadata: Optional tool calls, errors

    Returns:
        Stored message instance with ID populated
    """
    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        tool_metadata=tool_metadata,
        created_at=datetime.now(timezone.utc)
    )
    session.add(message)

    # Update conversation updated_at timestamp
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
