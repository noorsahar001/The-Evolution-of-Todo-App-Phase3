"""Chat API schemas.

Per contracts/chat-api.yaml: Request/response models for chat endpoint.
Per FR-001, FR-002, FR-003: JWT-authenticated chat.
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ChatRequest(BaseModel):
    """Request model for chat endpoint.

    Per FR-006: Support both new and continuing conversations.
    """

    conversation_id: Optional[int] = Field(
        None,
        description="Conversation ID to continue. Null to start new conversation."
    )
    message: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="User's message to the AI assistant"
    )


class ToolCall(BaseModel):
    """Tool call information in response."""

    tool_name: str
    parameters: Dict[str, Any]
    result: Dict[str, Any]


class ChatResponse(BaseModel):
    """Response model for chat endpoint.

    Per FR-027, FR-028: Include conversation_id and assistant response.
    """

    conversation_id: int = Field(..., description="Conversation ID for future requests")
    message_id: int = Field(..., description="Message ID of assistant's response")
    response: str = Field(..., description="AI assistant's response text")
    timestamp: str = Field(..., description="ISO 8601 timestamp of response")
    tool_calls: Optional[List[Dict[str, Any]]] = Field(
        default=None,
        description="Tool calls made during response generation (optional)"
    )
    error: Optional[bool] = Field(
        default=False,
        description="True if an error occurred"
    )


class ChatErrorResponse(BaseModel):
    """Error response model for chat endpoint."""

    detail: str = Field(..., description="Error message")
    error_code: Optional[str] = Field(None, description="Error code")
    conversation_id: Optional[int] = Field(None, description="Conversation ID if available")
