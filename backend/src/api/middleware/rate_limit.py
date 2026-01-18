"""Rate limiting middleware for API endpoints.

Per TASK-105: Implement rate limiting per user (5 requests per minute).
Per security best practices: Prevent abuse of AI chatbot endpoint.
"""

from collections import defaultdict
from datetime import datetime, timedelta
from typing import Dict, Tuple, Optional
import time
import threading

from fastapi import HTTPException, Request, status
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response
import logging

logger = logging.getLogger(__name__)


class RateLimitStore:
    """Thread-safe in-memory store for rate limiting.

    Per TASK-105: Track requests per user per minute.

    Note: For production with multiple workers/instances,
    consider using Redis instead of in-memory storage.
    """

    def __init__(self, requests_per_minute: int = 5, window_seconds: int = 60):
        """Initialize rate limit store.

        Args:
            requests_per_minute: Maximum requests allowed per window
            window_seconds: Time window in seconds
        """
        self.requests_per_minute = requests_per_minute
        self.window_seconds = window_seconds
        self._lock = threading.Lock()
        # Dict of user_id -> list of request timestamps
        self._requests: Dict[str, list] = defaultdict(list)

    def is_allowed(self, user_key: str) -> Tuple[bool, int, Optional[int]]:
        """Check if request is allowed for user.

        Args:
            user_key: Unique identifier for the user (user_id or IP)

        Returns:
            Tuple of (is_allowed, remaining_requests, retry_after_seconds)
        """
        now = time.time()
        window_start = now - self.window_seconds

        with self._lock:
            # Clean old requests outside the window
            self._requests[user_key] = [
                ts for ts in self._requests[user_key]
                if ts > window_start
            ]

            current_count = len(self._requests[user_key])
            remaining = max(0, self.requests_per_minute - current_count)

            if current_count >= self.requests_per_minute:
                # Calculate retry_after (when oldest request will expire)
                oldest_request = min(self._requests[user_key])
                retry_after = int(oldest_request + self.window_seconds - now) + 1
                return False, 0, retry_after

            # Record this request
            self._requests[user_key].append(now)
            return True, remaining - 1, None

    def clear_user(self, user_key: str) -> None:
        """Clear rate limit data for a user (for testing).

        Args:
            user_key: User identifier to clear
        """
        with self._lock:
            if user_key in self._requests:
                del self._requests[user_key]


# Global rate limit store (singleton)
_rate_limit_store: Optional[RateLimitStore] = None


def get_rate_limit_store() -> RateLimitStore:
    """Get or create the global rate limit store.

    Returns:
        RateLimitStore singleton instance
    """
    global _rate_limit_store
    if _rate_limit_store is None:
        _rate_limit_store = RateLimitStore(requests_per_minute=5, window_seconds=60)
    return _rate_limit_store


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Middleware for rate limiting specific endpoints.

    Per TASK-105: Apply rate limiting to chat endpoint.
    """

    def __init__(
        self,
        app,
        rate_limit_paths: list = None,
        requests_per_minute: int = 30
    ):
        """Initialize rate limit middleware.

        Args:
            app: FastAPI application
            rate_limit_paths: List of path patterns to rate limit (default: ["/api/*/chat"])
            requests_per_minute: Max requests per minute per user
        """
        super().__init__(app)
        self.rate_limit_paths = rate_limit_paths or ["/api/", "/chat"]
        # Create store with the specified requests_per_minute (not singleton)
        self.store = RateLimitStore(requests_per_minute=requests_per_minute, window_seconds=60)

    async def dispatch(
        self,
        request: Request,
        call_next: RequestResponseEndpoint
    ) -> Response:
        """Process request with rate limiting.

        Args:
            request: Incoming request
            call_next: Next handler in chain

        Returns:
            Response from handler or rate limit error
        """
        # Check if this path should be rate limited
        path = request.url.path
        should_limit = any(
            pattern in path for pattern in self.rate_limit_paths
        ) and "chat" in path

        if not should_limit:
            return await call_next(request)

        # Get user identifier (prefer user_id from path, fallback to IP)
        user_key = self._get_user_key(request)

        # Check rate limit
        is_allowed, remaining, retry_after = self.store.is_allowed(user_key)

        if not is_allowed:
            logger.warning(f"Rate limit exceeded for user: {user_key}")
            response = Response(
                content='{"detail": "Rate limit exceeded. Please wait before sending more messages."}',
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                media_type="application/json"
            )
            response.headers["X-RateLimit-Limit"] = str(self.store.requests_per_minute)
            response.headers["X-RateLimit-Remaining"] = "0"
            response.headers["Retry-After"] = str(retry_after)
            return response

        # Process request
        response = await call_next(request)

        # Add rate limit headers to response
        response.headers["X-RateLimit-Limit"] = str(self.store.requests_per_minute)
        response.headers["X-RateLimit-Remaining"] = str(remaining)

        return response

    def _get_user_key(self, request: Request) -> str:
        """Extract user identifier from request.

        Args:
            request: Incoming request

        Returns:
            User identifier string
        """
        # Try to get user_id from path (e.g., /api/123/chat)
        path_parts = request.url.path.split("/")
        for i, part in enumerate(path_parts):
            if part == "api" and i + 1 < len(path_parts):
                try:
                    user_id = int(path_parts[i + 1])
                    return f"user:{user_id}"
                except ValueError:
                    pass

        # Fallback to client IP
        client_ip = request.client.host if request.client else "unknown"
        return f"ip:{client_ip}"


async def rate_limit_dependency(request: Request) -> None:
    """Dependency for rate limiting individual endpoints.

    Use this as a dependency in specific routes instead of middleware.

    Usage:
        @router.post("/chat", dependencies=[Depends(rate_limit_dependency)])
        async def chat(...):
            ...

    Raises:
        HTTPException: If rate limit exceeded
    """
    store = get_rate_limit_store()

    # Get user identifier
    user_key = _get_user_key_from_request(request)

    is_allowed, remaining, retry_after = store.is_allowed(user_key)

    if not is_allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Please wait {retry_after} seconds before sending more messages.",
            headers={
                "X-RateLimit-Limit": "5",
                "X-RateLimit-Remaining": "0",
                "Retry-After": str(retry_after)
            }
        )


def _get_user_key_from_request(request: Request) -> str:
    """Extract user identifier from request for dependency.

    Args:
        request: Incoming request

    Returns:
        User identifier string
    """
    path_parts = request.url.path.split("/")
    for i, part in enumerate(path_parts):
        if part == "api" and i + 1 < len(path_parts):
            try:
                user_id = int(path_parts[i + 1])
                return f"user:{user_id}"
            except ValueError:
                pass

    client_ip = request.client.host if request.client else "unknown"
    return f"ip:{client_ip}"
