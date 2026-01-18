"""Tests for list_tasks MCP tool.

Per TASK-030: Unit tests for list_tasks tool.
"""

import pytest
from unittest.mock import MagicMock, patch


class TestListTasksTool:
    """Tests for list_tasks MCP tool handler."""

    @patch("src.ai.mcp.tools.list_tasks.list_tasks")
    def test_list_all_tasks(self, mock_list_tasks, session, test_user, test_tasks):
        """Test listing all tasks."""
        from src.ai.mcp.tools.list_tasks import handle_list_tasks

        mock_list_tasks.return_value = test_tasks

        result = handle_list_tasks(
            parameters={"filter": "all"},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert len(result["tasks"]) == 3
        assert result["filter_applied"] == "all"

    @patch("src.ai.mcp.tools.list_tasks.list_tasks")
    def test_list_pending_tasks(self, mock_list_tasks, session, test_user, test_tasks):
        """Test listing only pending tasks."""
        from src.ai.mcp.tools.list_tasks import handle_list_tasks

        # Filter to pending only
        pending = [t for t in test_tasks if not t.completed]
        mock_list_tasks.return_value = pending

        result = handle_list_tasks(
            parameters={"filter": "pending"},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert all(not t["completed"] for t in result["tasks"])
        assert result["filter_applied"] == "pending"

    @patch("src.ai.mcp.tools.list_tasks.list_tasks")
    def test_list_completed_tasks(self, mock_list_tasks, session, test_user, test_tasks):
        """Test listing only completed tasks."""
        from src.ai.mcp.tools.list_tasks import handle_list_tasks

        # Filter to completed only
        completed = [t for t in test_tasks if t.completed]
        mock_list_tasks.return_value = completed

        result = handle_list_tasks(
            parameters={"filter": "completed"},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert all(t["completed"] for t in result["tasks"])
        assert result["filter_applied"] == "completed"

    @patch("src.ai.mcp.tools.list_tasks.list_tasks")
    def test_list_empty_tasks(self, mock_list_tasks, session, test_user):
        """Test listing when no tasks exist."""
        from src.ai.mcp.tools.list_tasks import handle_list_tasks

        mock_list_tasks.return_value = []

        result = handle_list_tasks(
            parameters={},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert result["tasks"] == []
        assert result["total"] == 0

    def test_list_invalid_filter(self, session, test_user):
        """Test handling of invalid filter value."""
        from src.ai.mcp.tools.list_tasks import handle_list_tasks

        result = handle_list_tasks(
            parameters={"filter": "invalid"},
            session=session,
            user_id=test_user.id
        )

        # Should either default to "all" or return error
        assert "success" in result

    @patch("src.ai.mcp.tools.list_tasks.list_tasks")
    def test_list_tasks_with_limit(self, mock_list_tasks, session, test_user, test_tasks):
        """Test listing with limit parameter."""
        from src.ai.mcp.tools.list_tasks import handle_list_tasks

        mock_list_tasks.return_value = test_tasks[:2]

        result = handle_list_tasks(
            parameters={"limit": 2},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert len(result["tasks"]) <= 2
