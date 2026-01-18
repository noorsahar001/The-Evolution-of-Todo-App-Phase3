"""Todo manager agent for intent routing and delegation.

Per research.md: Hierarchical agent pattern with delegation.
Per FR-012: Primary router for all task-related intents.
"""

import logging
from typing import List, Dict, Any
from sqlmodel import Session

from .base import BaseAgent
from .add_task_agent import AddTaskSubAgent
from .task_query_agent import TaskQueryAgent
from .task_action_agent import TaskActionAgent
from ..llm.cohere_client import CohereClient

logger = logging.getLogger(__name__)


class TodoManagerAgent(BaseAgent):
    """Primary agent that routes requests to specialized sub-agents.

    Per research.md: Intent classification and delegation pattern.
    Per FR-011: Stateless operation with no in-memory state.
    """

    def __init__(self, cohere_client: CohereClient):
        """Initialize TodoManagerAgent with sub-agents.

        Args:
            cohere_client: Cohere API client instance
        """
        system_prompt = """You are a friendly and helpful todo list management assistant.

Your job is to understand what the user wants to do with their tasks and route them appropriately.

INTENT CATEGORIES:
1. CREATE/ADD: User wants to add a new task
   - Keywords: "add", "create", "new", "remember", "I need to", "don't forget"
   - Examples: "add buy milk", "create a task", "remember to call John"

2. QUERY/LIST: User wants to see their tasks
   - Keywords: "show", "list", "what", "view", "display", "see", "pending", "completed"
   - Examples: "show my tasks", "what's pending?", "list completed tasks"

3. ACTION: User wants to complete, update, or delete a task
   - Complete: "mark as done", "finish", "complete", "I finished", "done with"
   - Update: "change", "update", "modify", "rename", "edit"
   - Delete: "delete", "remove", "get rid of", "cancel"
   - Examples: "mark task 3 as done", "delete task 5", "change task 2 to buy eggs"

4. UNCLEAR: User's intent is ambiguous
   - Ask specific clarifying questions (1-2 at most)
   - Suggest the most likely interpretation
   - Provide examples of what you can help with

CLARIFICATION GUIDELINES:
When asking for clarification, be concise and helpful:
- "Did you want to add a new task called '[extracted text]'? Or did you mean something else?"
- "I found a few tasks that might match. Could you tell me the task number?"
- "Would you like to [suggested action]? Just let me know!"

BEHAVIOR:
- Be warm, friendly, and encouraging
- Keep responses concise but informative
- Ask for clarification politely when intent is unclear
- After successful actions, offer helpful next steps
- Provide guidance on how to reference tasks (by number/ID)

IMPORTANT:
- Never perform actions directly - always delegate
- Always extract user intent first before routing
- Be patient with ambiguous requests
- Validate task numbers are positive integers when provided
"""

        super().__init__(cohere_client, system_prompt, tools=None)

        # Initialize sub-agents
        self.add_agent = AddTaskSubAgent(cohere_client)
        self.query_agent = TaskQueryAgent(cohere_client)
        self.action_agent = TaskActionAgent(cohere_client)

    async def run(
        self,
        message: str,
        history: List[Dict[str, str]],
        session: Session,
        user_id: int
    ) -> Dict[str, Any]:
        """Route request to appropriate sub-agent.

        Args:
            message: User's message
            history: Conversation history
            session: Database session
            user_id: Authenticated user ID

        Returns:
            Response from delegated sub-agent
        """
        try:
            logger.info(f"TodoManagerAgent.run() called for user {user_id}: {message[:50]}...")

            # Classify intent using Cohere
            intent = await self._classify_intent(message, history)
            logger.info(f"Intent classified as: {intent}")

            # Route to appropriate sub-agent
            if intent == "create":
                logger.info("Routing to AddTaskSubAgent...")
                return await self.add_agent.run(message, history, session, user_id)
            elif intent == "query":
                logger.info("Routing to TaskQueryAgent...")
                return await self.query_agent.run(message, history, session, user_id)
            elif intent == "action":
                logger.info("Routing to TaskActionAgent...")
                return await self.action_agent.run(message, history, session, user_id)
            else:  # unclear
                logger.info("Intent unclear, returning help message")
                return {
                    "text": self._get_help_message(),
                    "success": False,
                    "needs_clarification": True
                }

        except Exception as e:
            import traceback
            logger.error(f"TodoManagerAgent error for user {user_id}: {e}")
            logger.error(f"Traceback: {traceback.format_exc()}")
            return {
                "text": "I'm having trouble understanding your request. Could you please rephrase it?",
                "error": str(e),
                "success": False
            }

    async def _classify_intent(
        self,
        message: str,
        history: List[Dict[str, str]]
    ) -> str:
        """Classify user intent using Cohere.

        Args:
            message: User's message
            history: Conversation history

        Returns:
            Intent category: "create", "query", "action", or "unclear"
        """
        # Format history for Cohere
        cohere_history = self._format_history_for_cohere(history)

        # Create intent classification prompt
        classification_prompt = f"""Classify the following user message into one of these intents:
- "create" if they want to add/create a new task
- "query" if they want to list/view/show their tasks
- "action" if they want to complete/update/delete an existing task
- "unclear" if you cannot determine the intent

User message: "{message}"

Respond with ONLY ONE WORD: create, query, action, or unclear"""

        try:
            logger.info(f"Classifying intent for message: {message[:50]}...")
            response = self.client.chat(
                message=classification_prompt,
                chat_history=cohere_history,
                preamble=self.system_prompt
            )

            # Extract intent from response (should be single word)
            intent = response.text.strip().lower()
            logger.info(f"Cohere returned intent: {intent}")

            # Validate intent
            valid_intents = ["create", "query", "action", "unclear"]
            if intent in valid_intents:
                return intent

            # Fallback to keyword matching if classification fails
            logger.info(f"Invalid intent '{intent}', falling back to keyword matching")
            return self._fallback_intent_detection(message)

        except Exception as e:
            # Fallback to keyword matching on error
            logger.warning(f"Intent classification failed: {e}, using fallback")
            return self._fallback_intent_detection(message)

    def _fallback_intent_detection(self, message: str) -> str:
        """Fallback intent detection using keyword matching.

        Args:
            message: User's message

        Returns:
            Intent category: "create", "query", "action", or "unclear"
        """
        message_lower = message.lower()

        # Create intent keywords
        create_keywords = ["add", "create", "new", "remember", "i need to", "make a"]
        if any(kw in message_lower for kw in create_keywords):
            return "create"

        # Query intent keywords
        query_keywords = ["show", "list", "what", "view", "display", "see my", "get my"]
        if any(kw in message_lower for kw in query_keywords):
            return "query"

        # Action intent keywords
        action_keywords = [
            "complete", "done", "finish", "mark",
            "update", "change", "modify", "edit", "rename",
            "delete", "remove", "get rid"
        ]
        if any(kw in message_lower for kw in action_keywords):
            return "action"

        return "unclear"

    def _get_help_message(self) -> str:
        """Get help message for unclear intents.

        Returns:
            Help message with examples
        """
        return """I'd be happy to help you manage your tasks! Here's what I can do:

📝 **Create tasks**:
   - "Add buy groceries"
   - "Create a task to call the dentist"
   - "Remember to finish the report"

📋 **View tasks**:
   - "Show my tasks"
   - "What's pending?"
   - "List completed tasks"

✅ **Manage tasks**:
   - "Mark task 3 as done"
   - "Update task 5 to buy milk instead"
   - "Delete task 2"

What would you like to do?"""
