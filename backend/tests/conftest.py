"""Pytest configuration and shared fixtures.

Per Phase 8: Test infrastructure for AI chatbot.
"""

import pytest
from unittest.mock import MagicMock, AsyncMock
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool

from src.models.user import User
from src.models.task import Task
from src.models.conversation import Conversation
from src.models.message import Message


@pytest.fixture(name="engine")
def engine_fixture():
    """Create in-memory SQLite engine for testing."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="session")
def session_fixture(engine):
    """Create database session for testing."""
    with Session(engine) as session:
        yield session


@pytest.fixture(name="test_user")
def test_user_fixture(session):
    """Create test user."""
    user = User(
        id=1,
        email="test@example.com",
        hashed_password="hashed_password_here"
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    return user


@pytest.fixture(name="test_tasks")
def test_tasks_fixture(session, test_user):
    """Create test tasks for user."""
    tasks = [
        Task(id=1, title="Buy groceries", user_id=test_user.id, completed=False),
        Task(id=2, title="Call dentist", user_id=test_user.id, completed=False),
        Task(id=3, title="Finish report", user_id=test_user.id, completed=True),
    ]
    for task in tasks:
        session.add(task)
    session.commit()
    return tasks


@pytest.fixture(name="test_conversation")
def test_conversation_fixture(session, test_user):
    """Create test conversation."""
    conversation = Conversation(
        id=1,
        user_id=test_user.id
    )
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


@pytest.fixture(name="mock_cohere_client")
def mock_cohere_client_fixture():
    """Create mock Cohere client."""
    client = MagicMock()

    # Mock chat response
    mock_response = MagicMock()
    mock_response.text = "I've added 'Buy groceries' to your task list!"
    mock_response.tool_calls = None
    client.chat.return_value = mock_response

    return client


@pytest.fixture(name="mock_cohere_client_with_tools")
def mock_cohere_client_with_tools_fixture():
    """Create mock Cohere client that returns tool calls."""
    client = MagicMock()

    # First response with tool call
    first_response = MagicMock()
    first_response.text = "Let me add that task for you."

    mock_tool_call = MagicMock()
    mock_tool_call.name = "add_task"
    mock_tool_call.parameters = {"title": "Buy groceries"}
    first_response.tool_calls = [mock_tool_call]

    # Second response after tool execution
    second_response = MagicMock()
    second_response.text = "Done! I've added 'Buy groceries' to your task list."
    second_response.tool_calls = None

    client.chat.side_effect = [first_response, second_response]

    return client
