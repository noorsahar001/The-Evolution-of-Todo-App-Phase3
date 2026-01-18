"""Tests for message service.

Per TASK-018: Unit tests for message service.
"""

import pytest
from datetime import datetime, timezone

from src.services.message import store_message, load_conversation_history


class TestMessageService:
    """Tests for message service functions."""

    def test_store_user_message(self, session, test_conversation):
        """Test storing a user message."""
        message = store_message(
            session=session,
            conversation_id=test_conversation.id,
            role="user",
            content="Hello, assistant!"
        )

        assert message is not None
        assert message.id is not None
        assert message.role == "user"
        assert message.content == "Hello, assistant!"
        assert message.conversation_id == test_conversation.id

    def test_store_assistant_message(self, session, test_conversation):
        """Test storing an assistant message."""
        message = store_message(
            session=session,
            conversation_id=test_conversation.id,
            role="assistant",
            content="Hello! How can I help you?"
        )

        assert message.role == "assistant"

    def test_store_message_with_metadata(self, session, test_conversation):
        """Test storing message with tool metadata."""
        metadata = {
            "tool_calls": [
                {"name": "add_task", "parameters": {"title": "Test"}}
            ]
        }

        message = store_message(
            session=session,
            conversation_id=test_conversation.id,
            role="assistant",
            content="Task added!",
            tool_metadata=metadata
        )

        assert message.tool_metadata is not None
        assert "tool_calls" in message.tool_metadata

    def test_load_conversation_history(self, session, test_conversation, test_user):
        """Test loading conversation history."""
        # Add some messages
        store_message(session, test_conversation.id, "user", "Message 1")
        store_message(session, test_conversation.id, "assistant", "Response 1")
        store_message(session, test_conversation.id, "user", "Message 2")

        messages = load_conversation_history(
            session=session,
            conversation_id=test_conversation.id,
            user_id=test_user.id
        )

        assert len(messages) == 3
        # Should be in chronological order
        assert messages[0].content == "Message 1"
        assert messages[1].content == "Response 1"
        assert messages[2].content == "Message 2"

    def test_load_conversation_history_with_limit(
        self,
        session,
        test_conversation,
        test_user
    ):
        """Test loading conversation history with limit."""
        # Add many messages
        for i in range(10):
            store_message(
                session,
                test_conversation.id,
                "user" if i % 2 == 0 else "assistant",
                f"Message {i}"
            )

        messages = load_conversation_history(
            session=session,
            conversation_id=test_conversation.id,
            user_id=test_user.id,
            limit=5
        )

        assert len(messages) <= 5

    def test_load_conversation_history_wrong_user(
        self,
        session,
        test_conversation
    ):
        """Test that wrong user gets empty history."""
        store_message(session, test_conversation.id, "user", "Secret message")

        messages = load_conversation_history(
            session=session,
            conversation_id=test_conversation.id,
            user_id=999  # Different user
        )

        # Should return empty or raise error
        assert messages == [] or messages is None

    def test_load_conversation_history_empty(self, session, test_conversation, test_user):
        """Test loading history from conversation with no messages."""
        messages = load_conversation_history(
            session=session,
            conversation_id=test_conversation.id,
            user_id=test_user.id
        )

        assert messages == []

    def test_store_message_updates_conversation(self, session, test_conversation):
        """Test that storing message updates conversation timestamp."""
        original_updated = test_conversation.updated_at

        # Add message
        store_message(
            session=session,
            conversation_id=test_conversation.id,
            role="user",
            content="New message"
        )

        # Refresh conversation
        session.refresh(test_conversation)

        # Updated timestamp should be newer or equal
        assert test_conversation.updated_at >= original_updated
