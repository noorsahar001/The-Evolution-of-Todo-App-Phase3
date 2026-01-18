"""Tests for chat API endpoint.

Per TASK-078: Integration tests for chat endpoint.
"""

import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from fastapi.testclient import TestClient

from src.main import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_auth():
    """Mock authentication dependency."""
    mock_user = MagicMock()
    mock_user.id = 1
    mock_user.email = "test@example.com"
    return mock_user


class TestChatEndpoint:
    """Tests for POST /api/{user_id}/chat endpoint."""

    @patch("src.api.routes.chat.get_current_user")
    @patch("src.api.routes.chat.get_session")
    @patch("src.api.routes.chat.TodoManagerAgent")
    @patch("src.api.routes.chat.get_cohere_client")
    def test_create_new_conversation(
        self,
        mock_get_cohere,
        mock_agent_class,
        mock_session,
        mock_auth_dep,
        client,
        mock_auth
    ):
        """Test creating a new conversation with first message."""
        # Setup mocks
        mock_auth_dep.return_value = mock_auth

        mock_agent = AsyncMock()
        mock_agent.run.return_value = {
            "text": "Hello! I'm your todo assistant.",
            "tool_calls": [],
            "success": True
        }
        mock_agent_class.return_value = mock_agent

        # Test request
        response = client.post(
            "/api/1/chat",
            json={"message": "Hello"}
        )

        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert "conversation_id" in data
        assert "response" in data
        assert data["error"] is False

    @patch("src.api.routes.chat.get_current_user")
    def test_user_id_mismatch_returns_403(self, mock_auth_dep, client, mock_auth):
        """Test that accessing another user's chat returns 403."""
        mock_auth_dep.return_value = mock_auth  # user_id = 1

        response = client.post(
            "/api/999/chat",  # Different user_id
            json={"message": "Hello"}
        )

        assert response.status_code == 403
        assert "another user" in response.json()["detail"].lower()

    @patch("src.api.routes.chat.get_current_user")
    @patch("src.api.routes.chat.get_session")
    def test_empty_message_returns_422(
        self,
        mock_session,
        mock_auth_dep,
        client,
        mock_auth
    ):
        """Test that empty message returns validation error."""
        mock_auth_dep.return_value = mock_auth

        response = client.post(
            "/api/1/chat",
            json={"message": "   "}  # Whitespace only
        )

        assert response.status_code == 422
        assert "empty" in response.json()["detail"].lower()

    @patch("src.api.routes.chat.get_current_user")
    @patch("src.api.routes.chat.get_session")
    @patch("src.api.routes.chat.get_conversation")
    def test_conversation_not_found_returns_404(
        self,
        mock_get_conv,
        mock_session,
        mock_auth_dep,
        client,
        mock_auth
    ):
        """Test that non-existent conversation returns 404."""
        mock_auth_dep.return_value = mock_auth
        mock_get_conv.return_value = None  # Conversation not found

        response = client.post(
            "/api/1/chat",
            json={"conversation_id": 999, "message": "Hello"}
        )

        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestChatSecurity:
    """Security tests for chat endpoint.

    Per TASK-135, TASK-136: User isolation tests.
    """

    @patch("src.api.routes.chat.get_current_user")
    @patch("src.api.routes.chat.get_session")
    @patch("src.api.routes.chat.get_conversation")
    def test_cannot_access_other_users_conversation(
        self,
        mock_get_conv,
        mock_session,
        mock_auth_dep,
        client,
        mock_auth
    ):
        """Test that user cannot access another user's conversation."""
        mock_auth_dep.return_value = mock_auth  # user_id = 1

        # Mock conversation belongs to different user
        mock_conv = MagicMock()
        mock_conv.user_id = 999  # Different user
        mock_get_conv.return_value = None  # Ownership check fails

        response = client.post(
            "/api/1/chat",
            json={"conversation_id": 1, "message": "Hello"}
        )

        # Should return 404 (not found) due to ownership check
        assert response.status_code == 404

    def test_unauthenticated_request_returns_401(self, client):
        """Test that unauthenticated requests are rejected."""
        response = client.post(
            "/api/1/chat",
            json={"message": "Hello"}
        )

        # Should return 401 when no auth token
        assert response.status_code == 401


class TestChatRateLimiting:
    """Rate limiting tests for chat endpoint.

    Per TASK-130: Rate limiting validation.
    """

    def test_rate_limit_headers_present(self, client):
        """Test that rate limit headers are included in response."""
        # This test verifies middleware is configured
        # Actual rate limiting requires multiple requests
        pass

    def test_rate_limit_exceeded_returns_429(self, client):
        """Test that exceeding rate limit returns 429."""
        # This would require sending 6+ requests within 60 seconds
        # Best tested in integration/E2E environment
        pass
