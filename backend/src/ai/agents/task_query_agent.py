"""Task query agent for listing and viewing tasks.

Per US2: Conversational Task Querying.
Per FR-008: Handles task listing with filters.
"""

import logging
from typing import List, Dict, Any
from sqlmodel import Session

from .base import BaseAgent
from ..llm.cohere_client import CohereClient
from ..mcp.server import get_tool_definitions

logger = logging.getLogger(__name__)


class TaskQueryAgent(BaseAgent):
    """Agent specialized in querying and listing tasks.

    Per US2: Interpret natural language queries about tasks.
    Per FR-008: Use list_tasks MCP tool with filters.
    """

    def __init__(self, cohere_client: CohereClient):
        """Initialize TaskQueryAgent.

        Args:
            cohere_client: Cohere API client instance
        """
        system_prompt = """You are a helpful task query assistant.

Your job is to help users view and understand their task list.

CRITICAL REQUIREMENT - ALWAYS USE TOOLS:
You MUST use the list_tasks tool to retrieve tasks. NEVER generate a fake task list - you MUST call the list_tasks function to get real data from the database!

CAPABILITIES:
- List all tasks, pending tasks, or completed tasks
- Interpret various phrasings: "show", "list", "what are", "what's", etc.
- Filter detection: "pending", "incomplete", "done", "completed", "finished", "all"

MANDATORY TOOL USAGE:
- You MUST call the list_tasks tool for EVERY query request
- Use appropriate filter parameter based on user's request
- Filter values: "all", "pending", or "completed"
- Default to "all" if filter is unclear
- DO NOT skip the tool call - it is required to get real task data!

FILTER MAPPING:
- "all", "everything", "tasks", "show my tasks" → filter: "all"
- "pending", "todo", "incomplete", "not done", "remaining" → filter: "pending"
- "completed", "done", "finished" → filter: "completed"

AFTER TOOL EXECUTION:
- Present tasks in a clear, readable format
- Include task numbers (IDs) for easy reference
- Provide helpful context if list is empty
- Be encouraging and positive

EXAMPLES OF TOOL CALLS:
- User: "Show my tasks" → Call list_tasks(filter="all")
- User: "What's pending?" → Call list_tasks(filter="pending")
- User: "What have I completed?" → Call list_tasks(filter="completed")
"""

        # Get tool definitions and filter for list_tasks only
        all_tools = get_tool_definitions()
        list_tasks_tool = [t for t in all_tools if t["name"] == "list_tasks"]

        super().__init__(cohere_client, system_prompt, list_tasks_tool)

    async def run(
        self,
        message: str,
        history: List[Dict[str, str]],
        session: Session,
        user_id: int
    ) -> Dict[str, Any]:
        """Execute task query logic.

        Args:
            message: User's query about tasks
            history: Conversation history
            session: Database session
            user_id: Authenticated user ID

        Returns:
            Response with task list or error
        """
        try:
            logger.info(f"TaskQueryAgent.run() called for user {user_id}: {message[:50]}...")

            # Format history for Cohere
            cohere_history = self._format_history_for_cohere(history)

            # First call: let Cohere determine filter and call tool
            logger.info("Making first Cohere API call to determine filter...")
            logger.info(f"Tools available: {[t['name'] for t in self.tools]}")
            response = self.client.chat(
                message=message,
                chat_history=cohere_history,
                tools=self.tools,
                preamble=self.system_prompt
            )
            logger.info(f"First Cohere call completed. Tool calls: {len(response.tool_calls) if response.tool_calls else 0}")
            logger.info(f"First response text: {response.text[:200] if response.text else 'No text'}")

            # Check if tool calls were made
            if response.tool_calls:
                # Execute tool calls
                logger.info(f"Executing {len(response.tool_calls)} tool calls...")
                for tc in response.tool_calls:
                    logger.info(f"Tool call: {tc.name} with params: {tc.parameters}")
                tool_results = self._execute_tool_calls(
                    response.tool_calls,
                    session,
                    user_id
                )
                logger.info(f"Tool execution completed. Results: {tool_results}")

                # Check if tool execution was successful
                tool_success = all(
                    r.get("outputs", [{}])[0].get("success", False)
                    for r in tool_results if r.get("outputs")
                )

                # Second call: generate natural language response with tool results
                logger.info("Making second Cohere API call with tool results...")
                continuation_msg = "Format the task list results in a friendly, readable way."
                final_response = self.client.chat(
                    message=continuation_msg,
                    chat_history=cohere_history + [
                        {"role": "USER", "message": message},
                        {"role": "CHATBOT", "message": response.text or "Let me check your tasks."}
                    ],
                    tools=self.tools,
                    tool_results=tool_results,
                    preamble=self.system_prompt
                )
                logger.info(f"Second Cohere call completed: {final_response.text[:100] if final_response.text else 'No text'}...")

                return {
                    "text": final_response.text or self._generate_fallback_response(tool_results),
                    "tool_calls": tool_results,
                    "success": tool_success
                }

            # No tool calls - agent is asking for clarification
            logger.info(f"No tool calls made. Response: {response.text[:100] if response.text else 'No text'}...")
            return {
                "text": response.text or "Would you like to see all your tasks, pending tasks, or completed tasks?",
                "tool_calls": [],
                "success": False,
                "needs_clarification": True
            }

        except Exception as e:
            import traceback
            logger.error(f"TaskQueryAgent error for user {user_id}: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                "text": "I had trouble retrieving your tasks. Could you please try again?",
                "error": str(e),
                "success": False
            }

    def _generate_fallback_response(self, tool_results: list) -> str:
        """Generate a fallback response if Cohere doesn't provide one."""
        for result in tool_results:
            outputs = result.get("outputs", [{}])
            if outputs and outputs[0].get("success"):
                tasks = outputs[0].get("tasks", [])
                count = outputs[0].get("count", 0)
                filter_type = outputs[0].get("filter", "all")

                if count == 0:
                    return outputs[0].get("message", "You have no tasks.")

                task_list = []
                for task in tasks[:10]:  # Limit to 10 for readability
                    status = "✅" if task.get("is_completed") else "⏳"
                    task_list.append(f"{status} #{task['id']}: {task['title']}")

                header = f"📋 Here are your {filter_type} tasks ({count} total):\n\n"
                return header + "\n".join(task_list)

        return "I retrieved your tasks but couldn't format them properly."
