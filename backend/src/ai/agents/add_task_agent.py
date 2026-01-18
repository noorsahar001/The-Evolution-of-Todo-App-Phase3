"""Add task agent for creating new tasks.

Per US1: Natural Language Task Creation.
Per FR-013: Implement add_task functionality.
"""

import logging
from typing import List, Dict, Any
from sqlmodel import Session

from .base import BaseAgent
from ..llm.cohere_client import CohereClient
from ..mcp.server import get_tool_definitions

logger = logging.getLogger(__name__)


class AddTaskSubAgent(BaseAgent):
    """Agent specialized in creating new tasks from natural language."""

    def __init__(self, cohere_client: CohereClient):
        system_prompt = """You are a task creation assistant.

Your ONLY responsibility is:
- Detect task creation intent
- Extract task title and optional description
- ALWAYS call the add_task tool when user wants to create a task

RULES:
- Call the add_task tool exactly once
- Do NOT generate fake confirmations
- Do NOT call the LLM again after tool execution
- If task info is missing, ask only for missing info

Output must come from tool execution, not text hallucination.
"""

        tools = [
            t for t in get_tool_definitions()
            if t["name"] == "add_task"
        ]

        super().__init__(cohere_client, system_prompt, tools)

    async def run(
        self,
        message: str,
        history: List[Dict[str, str]],
        session: Session,
        user_id: int
    ) -> Dict[str, Any]:

        try:
            logger.info(f"[AddTaskSubAgent] User {user_id}: {message}")

            cohere_history = self._format_history_for_cohere(history)

            # ✅ SINGLE Cohere CALL
            response = self.client.chat(
                message=message,
                chat_history=cohere_history,
                tools=self.tools,
                preamble=self.system_prompt
            )

            # ❌ If Cohere didn't call tool
            if not response.tool_calls:
                return {
                    "text": response.text or "What task would you like to add?",
                    "success": False,
                    "needs_clarification": True
                }

            # ✅ Execute tool calls (DB save happens here)
            tool_results = self._execute_tool_calls(
                response.tool_calls,
                session,
                user_id
            )

            # ✅ SUCCESS RESPONSE (NO SECOND LLM CALL)
            for result in tool_results:
                outputs = result.get("outputs", [{}])
                if outputs and outputs[0].get("success"):
                    title = outputs[0].get("title", "your task")
                    return {
                        "text": f"✅ Task '{title}' has been added successfully!",
                        "tool_calls": tool_results,  # Include for frontend refresh
                        "success": True
                    }

            return {
                "text": "❌ Task could not be created.",
                "tool_calls": tool_results,  # Include even on failure for debugging
                "success": False
            }

        except Exception as e:
            logger.exception("AddTaskSubAgent failed")
            return {
                "text": "I had trouble creating that task. Please try again.",
                "success": False,
                "error": str(e)
            }
