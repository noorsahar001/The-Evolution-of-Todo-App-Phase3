"""Tests for conversation service.

Per TASK-017: Unit tests for conversation service.
"""

import pytest
from unittest.mock import MagicMock, patch

from src.services.conversation import (
    create_conversation,
    get_conversation,
    list_user_conversations
)


class TestConversationService:
    """Tests for conversation service functions."""

    def test_create_conversation(self, session, test_user):
        """Test creating a new conversation."""
        conversation = create_conversation(
            session=session,
            user_id=test_user.id
        )

        assert conversation is not None
        assert conversation.id is not None
        assert conversation.user_id == test_user.id

    def test_get_conversation_exists(self, session, test_user, test_conversation):
        """Test getting an existing conversation."""
        conversation = get_conversation(
            session=session,
            conversation_id=test_conversation.id,
            user_id=test_user.id
        )

        assert conversation is not None
        assert conversation.id == test_conversation.id

    def test_get_conversation_not_found(self, session, test_user):
        """Test getting non-existent conversation."""
        conversation = get_conversation(
            session=session,
            conversation_id=999,
            user_id=test_user.id
        )

        assert conversation is None

    def test_get_conversation_wrong_user(self, session, test_user, test_conversation):
        """Test getting conversation with wrong user ID."""
        conversation = get_conversation(
            session=session,
            conversation_id=test_conversation.id,
            user_id=999  # Different user
        )

        assert conversation is None

    def test_list_user_conversations(self, session, test_user):
        """Test listing user's conversations."""
        # Create multiple conversations
        create_conversation(session=session, user_id=test_user.id)
        create_conversation(session=session, user_id=test_user.id)

        conversations = list_user_conversations(
            session=session,
            user_id=test_user.id
        )

        assert len(conversations) >= 2

    def test_list_user_conversations_with_limit(self, session, test_user):
        """Test listing conversations with limit."""
        # Create conversations
        for _ in range(5):
            create_conversation(session=session, user_id=test_user.id)

        conversations = list_user_conversations(
            session=session,
            user_id=test_user.id,
            limit=3
        )

        assert len(conversations) <= 3

    def test_list_user_conversations_empty(self, session):
        """Test listing conversations for user with none."""
        conversations = list_user_conversations(
            session=session,
            user_id=999  # Non-existent user
        )

        assert conversations == []
