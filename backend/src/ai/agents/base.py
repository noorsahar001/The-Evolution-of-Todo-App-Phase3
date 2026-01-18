"""Base agent class for AI chatbot.

Per FR-011: All agents MUST be stateless.
Per FR-012: Agents operate exclusively through MCP tools.
Per research.md: Agent patterns following OpenAI SDK concepts.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from sqlmodel import Session

from ..llm.cohere_client import CohereClient
from ..mcp.server import execute_tool


class BaseAgent(ABC):
    """Base class for all AI agents.

    Per FR-011: Stateless - no instance variables for conversation state.
    Per FR-012: Tool-first design - agents use MCP tools exclusively.
    """

    def __init__(
        self,
        cohere_client: CohereClient,
        system_prompt: str,
        tools: Optional[List[Dict[str, Any]]] = None
    ):
        """Initialize base agent.

        Args:
            cohere_client: Cohere API client instance
            system_prompt: System instructions for agent behavior
            tools: MCP tool definitions (optional)
        """
        self.client = cohere_client
        self.system_prompt = system_prompt
        self.tools = tools or []

    @abstractmethod
    async def run(
        self,
        message: str,
        history: List[Dict[str, str]],
        session: Session,
        user_id: int
    ) -> Dict[str, Any]:
        """Execute agent logic.

        Args:
            message: User's message
            history: Conversation history
            session: Database session for tool execution
            user_id: Authenticated user ID

        Returns:
            Agent response with text and metadata
        """
        pass

    def _execute_tool_calls(
        self,
        tool_calls: List[Any],
        session: Session,
        user_id: int
    ) -> List[Dict[str, Any]]:
        """Execute tool calls and return results.

        Args:
            tool_calls: Cohere tool calls from response
            session: Database session
            user_id: Authenticated user ID

        Returns:
            List of tool results in Cohere-compatible format
        """
        import logging
        logger = logging.getLogger(__name__)
        tool_results = []

        for tool_call in tool_calls:
            tool_name = tool_call.name
            # Copy parameters to avoid modifying the original
            parameters = dict(tool_call.parameters) if tool_call.parameters else {}

            logger.info(f"Executing tool '{tool_name}' with params: {parameters}")

            # Inject user_id if not present (security: always use authenticated user)
            if "user_id" not in parameters:
                parameters["user_id"] = user_id

            # Execute tool
            result = execute_tool(tool_name, parameters, session)
            logger.info(f"Tool '{tool_name}' result: {result}")

            # Format for Cohere API - must use dict format for 'call'
            # Cohere SDK v5+ expects a specific structure for tool_results
            tool_results.append({
                "call": {
                    "name": tool_call.name,
                    "parameters": parameters
                },
                "outputs": [result]  # Result is already a dict from tool handler
            })

        return tool_results

    def _format_history_for_cohere(
        self,
        history: List[Dict[str, str]]
    ) -> List[Dict[str, str]]:
        """Format conversation history for Cohere API.

        Args:
            history: Messages with role and content

        Returns:
            Cohere-formatted chat history
        """
        cohere_history = []

        for msg in history:
            role = msg.get("role", "user")
            content = msg.get("content", "")

            # Map roles to Cohere format
            cohere_role = "USER" if role == "user" else "CHATBOT"

            cohere_history.append({
                "role": cohere_role,
                "message": content
            })

        return cohere_history
