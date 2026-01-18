/**
 * Chat API client for AI-powered todo management.
 *
 * Per contracts/chat-api.yaml: ChatRequest/ChatResponse interfaces.
 * Per FR-001, FR-002: JWT authentication required.
 */

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

/**
 * Chat request payload
 */
export interface ChatRequest {
  conversation_id: number | null;
  message: string;
}

/**
 * Tool call result from backend
 * Matches the Cohere tool_results format used by agents
 */
export interface ToolCallResult {
  call: {
    name: string;
    parameters: Record<string, any>;
  };
  outputs: Array<{
    success: boolean;
    task_id?: number;
    title?: string;
    message?: string;
    error?: string;
    [key: string]: any;
  }>;
}

/**
 * Chat response from API
 */
export interface ChatResponse {
  conversation_id: number;
  message_id: number;
  response: string;
  timestamp: string;
  tool_calls?: ToolCallResult[];
  error?: boolean;
}

/**
 * Error response from API
 */
export interface ChatErrorResponse {
  detail: string;
  error_code?: string;
  conversation_id?: number;
}

/**
 * Chat API error class
 */
export class ChatAPIError extends Error {
  constructor(
    message: string,
    public statusCode: number,
    public errorCode?: string,
    public conversationId?: number
  ) {
    super(message);
    this.name = 'ChatAPIError';
  }
}

/**
 * Send a chat message to the AI assistant
 *
 * @param userId - Authenticated user ID
 * @param request - Chat request payload
 * @param token - JWT access token
 * @returns Chat response with assistant's reply
 * @throws ChatAPIError on API errors
 */
export async function sendChatMessage(
  userId: number,
  request: ChatRequest,
  token: string
): Promise<ChatResponse> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/${userId}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(request),
    });

    // Parse response
    const data = await response.json();

    // Handle error responses
    if (!response.ok) {
      // TASK-082: Handle specific error codes
      switch (response.status) {
        case 401:
          throw new ChatAPIError(
            'Please log in again to continue',
            401,
            'unauthorized'
          );
        case 403:
          throw new ChatAPIError(
            'You do not have permission to access this chat',
            403,
            'forbidden'
          );
        case 404:
          throw new ChatAPIError(
            data.detail || 'Conversation not found',
            404,
            'not_found',
            data.conversation_id
          );
        case 422:
          throw new ChatAPIError(
            data.detail || 'Invalid message format',
            422,
            'validation_error'
          );
        case 500:
          throw new ChatAPIError(
            'Something went wrong. Please try again.',
            500,
            'internal_error'
          );
        default:
          throw new ChatAPIError(
            data.detail || 'An unexpected error occurred',
            response.status,
            'unknown_error'
          );
      }
    }

    return data as ChatResponse;
  } catch (error) {
    // Re-throw ChatAPIError
    if (error instanceof ChatAPIError) {
      throw error;
    }

    // Handle network errors
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new ChatAPIError(
        'Unable to connect to server. Please check your internet connection.',
        0,
        'network_error'
      );
    }

    // Handle other errors
    throw new ChatAPIError(
      'An unexpected error occurred. Please try again.',
      0,
      'unknown_error'
    );
  }
}

/**
 * Get access token from localStorage
 *
 * @returns JWT access token or null
 */
export function getAccessToken(): string | null {
  if (typeof window === 'undefined') return null;
  return localStorage.getItem('access_token');
}

/**
 * Get user ID from localStorage
 *
 * @returns User ID or null
 */
export function getUserId(): number | null {
  if (typeof window === 'undefined') return null;
  const userId = localStorage.getItem('user_id');
  return userId ? parseInt(userId, 10) : null;
}
