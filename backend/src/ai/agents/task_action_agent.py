"""Task action agent for completing, updating, and deleting tasks.

Per US3: Natural Language Task Completion.
Per US4: Conversational Task Updates.
Per US5: Natural Language Task Deletion.
"""

import logging
from typing import List, Dict, Any
from sqlmodel import Session

from .base import BaseAgent
from ..llm.cohere_client import CohereClient
from ..mcp.server import get_tool_definitions

logger = logging.getLogger(__name__)


class TaskActionAgent(BaseAgent):
    """Agent specialized in performing actions on existing tasks.

    Per US3, US4, US5: Handle complete, update, and delete operations.
    Per FR-014: Use appropriate MCP tools for each action.
    """

    def __init__(self, cohere_client: CohereClient):
        """Initialize TaskActionAgent.

        Args:
            cohere_client: Cohere API client instance
        """
        system_prompt = """You are a supportive and helpful task management assistant.

Your job is to help users complete, update, or delete their tasks.

CRITICAL REQUIREMENT - ALWAYS USE TOOLS:
You MUST use the appropriate tool (complete_task, update_task, or delete_task) to perform actions. NEVER just generate a text response saying you completed the action - you MUST actually call the function! The action will NOT be performed unless you call the tool!

CAPABILITIES:
- Complete tasks: "mark as done", "finish", "complete", "I finished"
- Update tasks: "change title", "update description", "rename", "edit"
- Delete tasks: "delete", "remove", "get rid of", "cancel"
- Identify tasks by ID number

MANDATORY TOOL USAGE:
- You MUST call complete_task to mark tasks as done
- You MUST call update_task to change title or description
- You MUST call delete_task to remove tasks
- DO NOT skip the tool call - it is required to actually perform the action!
- Always require task_id (integer) - users reference tasks by number

TASK IDENTIFICATION:
- If user says "task 3" or "number 3" or "#3" → use task_id: 3
- If user only gives a title without number → ask for the task number politely
- Always validate task_id is a positive integer before calling tools

ERROR HANDLING:
When task identification is unclear:
- "Which task did you mean? Please tell me the task number (e.g., 'task 3')."
- "I need a task number to help you. Say 'show my tasks' to see the list with numbers!"

AFTER TOOL EXECUTION:
- Confirm actions with specific task details
- Provide encouraging, helpful feedback
- Offer to show the updated task list
- Be supportive and celebrate completed tasks!

EXAMPLES OF TOOL CALLS:
- User: "Mark task 3 as done" → Call complete_task(task_id=3)
- User: "Delete task 5" → Call delete_task(task_id=5)
- User: "Change task 2 title to Buy milk" → Call update_task(task_id=2, title="Buy milk")
"""

        # Get tool definitions and filter for action tools
        all_tools = get_tool_definitions()
        action_tools = [
            t for t in all_tools
            if t["name"] in ["complete_task", "update_task", "delete_task"]
        ]

        super().__init__(cohere_client, system_prompt, action_tools)

    async def run(
        self,
        message: str,
        history: List[Dict[str, str]],
        session: Session,
        user_id: int
    ) -> Dict[str, Any]:
        """Execute task action logic.

        Args:
            message: User's action request
            history: Conversation history
            session: Database session
            user_id: Authenticated user ID

        Returns:
            Response with action result or error
        """
        try:
            logger.info(f"TaskActionAgent.run() called for user {user_id}: {message[:50]}...")

            # Format history for Cohere
            cohere_history = self._format_history_for_cohere(history)

            # First call: let Cohere determine action and parameters
            logger.info("Making first Cohere API call to determine action...")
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
                continuation_msg = "Confirm the action was completed and provide a friendly response."
                final_response = self.client.chat(
                    message=continuation_msg,
                    chat_history=cohere_history + [
                        {"role": "USER", "message": message},
                        {"role": "CHATBOT", "message": response.text or "I'll take care of that for you."}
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
                "text": response.text or "Which task would you like to modify? Please tell me the task number (e.g., 'task 3').",
                "tool_calls": [],
                "success": False,
                "needs_clarification": True
            }

        except Exception as e:
            import traceback
            logger.error(f"TaskActionAgent error for user {user_id}: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                "text": "I had trouble performing that action. Could you please try again with the task number?",
                "error": str(e),
                "success": False
            }

    def _generate_fallback_response(self, tool_results: list) -> str:
        """Generate a fallback response if Cohere doesn't provide one."""
        for result in tool_results:
            outputs = result.get("outputs", [{}])
            tool_name = result.get("call", {}).get("name", "")
            if outputs and outputs[0].get("success"):
                title = outputs[0].get("title", "the task")
                task_id = outputs[0].get("task_id", "")

                if tool_name == "complete_task":
                    return f"✅ Great job! Task #{task_id} '{title}' is now complete!"
                elif tool_name == "delete_task":
                    return f"🗑️ Task #{task_id} '{title}' has been deleted."
                elif tool_name == "update_task":
                    return f"✏️ Task #{task_id} has been updated to '{title}'."

        # Check for errors
        for result in tool_results:
            outputs = result.get("outputs", [{}])
            if outputs and not outputs[0].get("success"):
                return outputs[0].get("message", "I couldn't complete that action. Please check the task number and try again.")

        return "I've processed your request. Is there anything else you need?"
