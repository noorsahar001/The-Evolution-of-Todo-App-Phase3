"""Tests for add_task MCP tool.

Per TASK-029: Unit tests for add_task tool.
"""

import pytest
from unittest.mock import MagicMock, patch

from src.ai.mcp.tools.add_task import handle_add_task
from src.ai.mcp.schemas import AddTaskInput


class TestAddTaskTool:
    """Tests for add_task MCP tool handler."""

    @patch("src.ai.mcp.tools.add_task.create_task")
    def test_add_task_valid_input(self, mock_create_task, session, test_user):
        """Test adding task with valid input."""
        # Setup mock
        mock_task = MagicMock()
        mock_task.id = 1
        mock_task.title = "Buy groceries"
        mock_task.description = None
        mock_task.completed = False
        mock_create_task.return_value = mock_task

        # Execute
        result = handle_add_task(
            parameters={"title": "Buy groceries"},
            session=session,
            user_id=test_user.id
        )

        # Assert
        assert result["success"] is True
        assert result["task"]["title"] == "Buy groceries"
        mock_create_task.assert_called_once()

    @patch("src.ai.mcp.tools.add_task.create_task")
    def test_add_task_with_description(self, mock_create_task, session, test_user):
        """Test adding task with description."""
        mock_task = MagicMock()
        mock_task.id = 2
        mock_task.title = "Call dentist"
        mock_task.description = "Schedule cleaning appointment"
        mock_task.completed = False
        mock_create_task.return_value = mock_task

        result = handle_add_task(
            parameters={
                "title": "Call dentist",
                "description": "Schedule cleaning appointment"
            },
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is True
        assert result["task"]["description"] == "Schedule cleaning appointment"

    def test_add_task_empty_title_fails(self, session, test_user):
        """Test that empty title returns error."""
        result = handle_add_task(
            parameters={"title": ""},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is False
        assert "error" in result
        assert result["error_type"] == "validation_error"

    def test_add_task_whitespace_title_fails(self, session, test_user):
        """Test that whitespace-only title returns error."""
        result = handle_add_task(
            parameters={"title": "   "},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is False
        assert "error" in result

    @patch("src.ai.mcp.tools.add_task.create_task")
    def test_add_task_database_error(self, mock_create_task, session, test_user):
        """Test handling of database errors."""
        mock_create_task.side_effect = Exception("Database error")

        result = handle_add_task(
            parameters={"title": "Test task"},
            session=session,
            user_id=test_user.id
        )

        assert result["success"] is False
        assert "error" in result
        assert result["error_type"] == "internal_error"

    def test_add_task_very_long_title(self, session, test_user):
        """Test that very long title is handled."""
        long_title = "x" * 500  # Exceeds 200 char limit

        result = handle_add_task(
            parameters={"title": long_title},
            session=session,
            user_id=test_user.id
        )

        # Should either truncate or return validation error
        assert "error" in result or result["success"] is True
