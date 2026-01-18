"""Tests for complete_task MCP tool.

Per TASK-031: Unit tests for complete_task tool.
"""

import pytest
from unittest.mock import MagicMock, patch


class TestCompleteTaskTool:
    """Tests for complete_task MCP tool handler."""

    @patch("src.ai.mcp.tools.complete_task.toggle_task")
    @patch("src.ai.mcp.tools.complete_task.get_task")
    def test_complete_task_success(
        self,
        mock_get_task,
        mock_toggle_task,
        session,
        test_user,
        test_tasks
    ):
        """Test completing a task successfully."""
        from src.ai.mcp.tools.complete_task import handle_complete_task

        task = test_tasks[0]
        mock_get_task.return_value = task

        completed_task = MagicMock()
        completed_task.id = task.id
        completed_task.title = task.title
        completed_task.completed = True
        mock_toggle_task.return_value = completed_task

        result = handle_complete_task(
            parameters={"task_id": task.id},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert result["task"]["completed"] is True
        assert "message" in result

    @patch("src.ai.mcp.tools.complete_task.get_task")
    def test_complete_task_not_found(self, mock_get_task, session, test_user):
        """Test completing non-existent task."""
        from src.ai.mcp.tools.complete_task import handle_complete_task

        mock_get_task.return_value = None

        result = handle_complete_task(
            parameters={"task_id": 999},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is False
        assert result["error_type"] == "not_found"

    @patch("src.ai.mcp.tools.complete_task.get_task")
    def test_complete_task_unauthorized(self, mock_get_task, session, test_user):
        """Test completing another user's task."""
        from src.ai.mcp.tools.complete_task import handle_complete_task

        # Task belongs to different user
        other_user_task = MagicMock()
        other_user_task.user_id = 999  # Different user
        mock_get_task.return_value = other_user_task

        result = handle_complete_task(
            parameters={"task_id": 1},
            session=session,
            user_id=test_user.id
        )

        # Should return not_found or unauthorized
        assert result["success"] is False
        assert result["error_type"] in ["not_found", "unauthorized"]

    def test_complete_task_invalid_id(self, session, test_user):
        """Test completing task with invalid ID."""
        from src.ai.mcp.tools.complete_task import handle_complete_task

        result = handle_complete_task(
            parameters={"task_id": -1},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is False
        assert "error" in result

    def test_complete_task_missing_id(self, session, test_user):
        """Test completing task without ID."""
        from src.ai.mcp.tools.complete_task import handle_complete_task

        result = handle_complete_task(
            parameters={},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is False
        assert result["error_type"] == "validation_error"
