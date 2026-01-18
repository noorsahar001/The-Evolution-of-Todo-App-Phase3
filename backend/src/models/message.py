from datetime import datetime, timezone
from typing import Optional
from sqlmodel import Field, SQLModel, Column, JSON, Text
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
    tool_metadata: Optional[dict] = Field(
        default=None,
        sa_column=Column("tool_metadata", JSONB, nullable=True)
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        nullable=False,
        index=True  # Indexed for chronological queries
    )
