"""Chat API endpoint for AI-powered todo management.

Per FR-001, FR-002, FR-003: JWT-authenticated chat with user_id validation.
Per FR-005: Stateless operation - reconstruct conversation from database.
Per FR-006: Support creating new conversations and continuing existing ones.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session
from datetime import datetime, timezone
from typing import Optional
import logging

from ...core.database import get_session
from ...api.deps import get_current_user
from ...models.user import User
from ...api.schemas.chat import ChatRequest, ChatResponse, ChatErrorResponse
from ...services.conversation import create_conversation, get_conversation
from ...services.message import store_message, load_conversation_history
from ...ai.llm.cohere_client import get_cohere_client
from ...ai.agents.todo_manager import TodoManagerAgent

# Set up logger
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["chat"])


@router.post(
    "/{user_id}/chat",
    response_model=ChatResponse,
    status_code=status.HTTP_200_OK,
    responses={
        401: {"model": ChatErrorResponse, "description": "Unauthorized - Invalid JWT"},
        403: {"model": ChatErrorResponse, "description": "Forbidden - user_id mismatch"},
        404: {"model": ChatErrorResponse, "description": "Conversation not found"},
        422: {"model": ChatErrorResponse, "description": "Validation error"},
        500: {"model": ChatErrorResponse, "description": "Internal server error"}
    }
)
async def chat(
    user_id: int,
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
) -> ChatResponse:
    """AI chatbot endpoint for natural language todo management.

    Per FR-001, FR-002: JWT authentication required.
    Per FR-003: user_id in path must match JWT user_id.
    Per FR-005: Stateless - load conversation history from database.
    Per FR-006: Create new conversation if conversation_id is None.

    Args:
        user_id: User ID from path (must match JWT)
        request: Chat request with message and optional conversation_id
        current_user: Authenticated user from JWT
        session: Database session

    Returns:
        Chat response with assistant's reply

    Raises:
        HTTPException: Various HTTP errors (401, 403, 404, 422, 500)
    """
    try:
        # Validate user_id matches JWT (TASK-065)
        if user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Cannot access another user's chat"
            )

        # Validate message not empty
        if not request.message or not request.message.strip():
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Message cannot be empty"
            )

        # Get or create conversation (TASK-066, TASK-067)
        conversation = None
        conversation_history = []

        if request.conversation_id:
            # Load existing conversation
            conversation = get_conversation(
                session=session,
                conversation_id=request.conversation_id,
                user_id=user_id
            )

            if not conversation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Conversation {request.conversation_id} not found"
                )

            # Load conversation history (TASK-068)
            messages = load_conversation_history(
                session=session,
                conversation_id=request.conversation_id,
                user_id=user_id,
                limit=50
            )

            # Format history for agent
            conversation_history = [
                {"role": msg.role, "content": msg.content}
                for msg in messages
            ]

        else:
            # Create new conversation
            conversation = create_conversation(session=session, user_id=user_id)

        conversation_id = conversation.id

        # Store user message (TASK-069)
        store_message(
            session=session,
            conversation_id=conversation_id,
            role="user",
            content=request.message.strip()
        )

        # Execute TodoManagerAgent (TASK-070)
        try:
            logger.info(f"Starting agent execution for user {user_id}, message: {request.message[:50]}...")

            cohere_client = get_cohere_client()
            agent = TodoManagerAgent(cohere_client)

            agent_response = await agent.run(
                message=request.message.strip(),
                history=conversation_history,
                session=session,
                user_id=user_id
            )

            logger.info(f"Agent response received for user {user_id}: success={agent_response.get('success', 'N/A')}")

            # Extract response text and tool calls (TASK-071)
            response_text = agent_response.get("text", "I'm having trouble processing that request.")
            tool_calls = agent_response.get("tool_calls", [])

            # Log if there was an agent-level error
            if agent_response.get("error"):
                logger.warning(f"Agent returned error for user {user_id}: {agent_response.get('error')}")

            # Store assistant response (TASK-072)
            assistant_message = store_message(
                session=session,
                conversation_id=conversation_id,
                role="assistant",
                content=response_text,
                tool_metadata={"tool_calls": tool_calls} if tool_calls else None
            )

            # Format and return response (TASK-073)
            return ChatResponse(
                conversation_id=conversation_id,
                message_id=assistant_message.id,
                response=response_text,
                timestamp=assistant_message.created_at.isoformat(),
                tool_calls=tool_calls if tool_calls else None,
                error=False
            )

        except Exception as agent_error:
            # Graceful degradation for Cohere API failures (TASK-076)
            import traceback
            error_traceback = traceback.format_exc()
            logger.error(f"Agent execution error for user {user_id}: {agent_error}")
            logger.error(f"Full traceback: {error_traceback}")

            # Store error message for continuity
            error_message = "I'm having trouble processing your request right now. Please try again in a moment."
            assistant_message = store_message(
                session=session,
                conversation_id=conversation_id,
                role="assistant",
                content=error_message,
                tool_metadata={"error": str(agent_error), "traceback": error_traceback}
            )

            return ChatResponse(
                conversation_id=conversation_id,
                message_id=assistant_message.id,
                response=error_message,
                timestamp=assistant_message.created_at.isoformat(),
                tool_calls=None,
                error=True
            )

    except HTTPException:
        # Re-raise HTTP exceptions
        raise

    except Exception as e:
        # Internal server error (TASK-075)
        logger.error(f"Unexpected error in chat endpoint for user {user_id}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An unexpected error occurred. Please try again."
        )
