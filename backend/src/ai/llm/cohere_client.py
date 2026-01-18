"""Cohere API client wrapper.

Per FR-025: Use Cohere API exclusively for language generation.
Per research.md: Cohere integration patterns.

Updated for Cohere SDK v5+ compatibility (January 2025):
- Uses 'command-a-03-2025' model (command-r-plus deprecated Sept 2025)
- Proper exception handling for SDK v5+
- Exponential backoff retry logic
"""

import logging
import time
import traceback
from typing import Optional, List, Dict, Any, Union

import cohere

from ...core.config import settings

logger = logging.getLogger(__name__)

# Default model - command-a-03-2025 is the current supported model
# Note: command-r-plus was deprecated on September 15, 2025
DEFAULT_MODEL = "command-a-03-2025"


def _is_rate_limit_error(error: Exception) -> bool:
    """Check if an exception is a rate limit error (429).

    Works across different Cohere SDK versions by checking multiple indicators.
    """
    error_str = str(error).lower()
    error_type = type(error).__name__.lower()

    # Check by exception type name
    if "toomanyrequests" in error_type or "ratelimit" in error_type:
        return True

    # Check by status code if available
    if hasattr(error, "status_code") and error.status_code == 429:
        return True

    # Check by error message
    if "429" in error_str or "rate limit" in error_str or "too many requests" in error_str:
        return True

    return False


def _is_not_found_error(error: Exception) -> bool:
    """Check if an exception is a not found error (404).

    This typically indicates a deprecated/removed model.
    """
    error_str = str(error).lower()
    error_type = type(error).__name__.lower()

    if "notfound" in error_type:
        return True

    if hasattr(error, "status_code") and error.status_code == 404:
        return True

    if "404" in error_str or "not found" in error_str:
        return True

    return False


def _is_bad_request_error(error: Exception) -> bool:
    """Check if an exception is a bad request error (400)."""
    error_str = str(error).lower()
    error_type = type(error).__name__.lower()

    if "badrequest" in error_type:
        return True

    if hasattr(error, "status_code") and error.status_code == 400:
        return True

    return False


def _is_retryable_error(error: Exception) -> bool:
    """Check if an error is retryable (rate limit or server error)."""
    if _is_rate_limit_error(error):
        return True

    # Server errors (5xx) are retryable
    if hasattr(error, "status_code") and 500 <= error.status_code < 600:
        return True

    error_str = str(error).lower()
    if "internal server error" in error_str or "service unavailable" in error_str:
        return True

    return False


class CohereClient:
    """Wrapper for Cohere API client with error handling and retry logic.

    Per FR-025: Cohere API only (no OpenAI/Gemini).

    Compatible with Cohere Python SDK v5+ (cohere>=5.0.0).
    Uses 'command-a-03-2025' model by default.
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        """Initialize Cohere client.

        Args:
            api_key: Cohere API key (defaults to settings.cohere_api_key)
            model: Model name (defaults to settings.cohere_model or DEFAULT_MODEL)
        """
        self.api_key = api_key or settings.cohere_api_key

        # Use provided model, settings model, or default
        configured_model = model or settings.cohere_model

        # Warn if using deprecated model and fall back to default
        deprecated_models = ["command-r-plus", "command-r", "command-nightly"]
        if configured_model in deprecated_models:
            logger.warning(
                f"Model '{configured_model}' is deprecated as of September 2025. "
                f"Falling back to '{DEFAULT_MODEL}'. "
                f"Update COHERE_MODEL in your .env file."
            )
            self.model = DEFAULT_MODEL
        else:
            self.model = configured_model or DEFAULT_MODEL

        # Validate API key is present
        if not self.api_key:
            logger.error("Cohere API key is not configured!")
            raise ValueError("COHERE_API_KEY must be set in environment variables")

        logger.info(f"Initializing Cohere client with model: {self.model}")

        # Initialize the Cohere client (SDK v5+ uses Client class)
        self.client = cohere.Client(api_key=self.api_key)

    def chat(
        self,
        message: str,
        chat_history: Optional[List[Dict[str, str]]] = None,
        tools: Optional[List[Dict[str, Any]]] = None,
        tool_results: Optional[List[Dict[str, Any]]] = None,
        preamble: Optional[str] = None,
        max_retries: int = 3,
        base_delay: float = 1.0
    ) -> Any:
        """Send chat completion request to Cohere.

        Args:
            message: User's current message
            chat_history: Previous messages [{"role": "USER"|"CHATBOT", "message": "..."}]
            tools: Tool definitions for function calling
            tool_results: Results from previous tool calls for continuation
            preamble: System instructions
            max_retries: Maximum retry attempts for API failures
            base_delay: Base delay in seconds for exponential backoff

        Returns:
            Cohere chat response with text and optional tool_calls

        Raises:
            Exception: If API request fails after all retries
        """
        attempt = 0
        last_error: Optional[Exception] = None

        # Enhanced logging for debugging
        logger.info(f"Cohere chat request - message: '{message[:100] if message else 'empty'}...'")
        logger.info(f"  - chat_history length: {len(chat_history) if chat_history else 0}")
        logger.info(f"  - tools: {[t.get('name') for t in tools] if tools else 'none'}")
        logger.info(f"  - tool_results: {len(tool_results) if tool_results else 0}")
        logger.info(f"  - model: {self.model}")

        while attempt < max_retries:
            try:
                # Build request parameters
                request_params: Dict[str, Any] = {
                    "message": message,
                    "chat_history": chat_history or [],
                    "preamble": preamble,
                    "model": self.model
                }

                # Only add tools if provided
                if tools:
                    request_params["tools"] = tools

                # Only add tool_results if provided
                if tool_results:
                    request_params["tool_results"] = tool_results

                logger.debug(f"Sending Cohere request (attempt {attempt + 1}/{max_retries})")
                response = self.client.chat(**request_params)

                # Log response details
                logger.info("Cohere response received:")
                logger.info(f"  - text: '{response.text[:100] if response.text else 'empty'}...'")
                logger.info(f"  - tool_calls: {len(response.tool_calls) if response.tool_calls else 0}")
                if response.tool_calls:
                    for tc in response.tool_calls:
                        logger.info(f"    - Tool call: {tc.name}({tc.parameters})")

                return response

            except Exception as e:
                attempt += 1
                last_error = e

                # Handle 404 errors (model not found) - don't retry, fail immediately
                if _is_not_found_error(e):
                    logger.error(
                        f"Model '{self.model}' not found (404). "
                        f"This model may have been deprecated. "
                        f"Please update COHERE_MODEL in your .env file to a supported model "
                        f"like '{DEFAULT_MODEL}'."
                    )
                    raise ValueError(
                        f"Cohere model '{self.model}' not found. "
                        f"Please update to a supported model like '{DEFAULT_MODEL}'."
                    ) from e

                # Handle bad request errors - don't retry
                if _is_bad_request_error(e):
                    logger.error(f"Cohere bad request error: {e}")
                    raise

                # Handle retryable errors (rate limit, server errors)
                if _is_retryable_error(e):
                    if _is_rate_limit_error(e):
                        logger.warning(f"Cohere rate limit hit, attempt {attempt}/{max_retries}")
                    else:
                        logger.warning(f"Cohere server error, attempt {attempt}/{max_retries}: {e}")

                    if attempt < max_retries:
                        # Exponential backoff: 1, 2, 4, 8 seconds...
                        wait_time = base_delay * (2 ** (attempt - 1))
                        logger.info(f"Waiting {wait_time:.1f}s before retry...")
                        time.sleep(wait_time)
                        continue

                    logger.error(f"Cohere API error persists after {max_retries} attempts: {e}")
                    raise

                # Non-retryable errors - fail immediately
                logger.error(f"Unexpected Cohere error: {e}")
                logger.error(f"Traceback: {traceback.format_exc()}")
                raise

        # If we get here, all retries failed
        if last_error:
            raise last_error

        # Should never reach here, but satisfy type checker
        raise RuntimeError("Unexpected state: no response and no error")


def get_cohere_client() -> CohereClient:
    """Get singleton Cohere client instance.

    Returns:
        Cohere client instance

    Note:
        The singleton is reset if the instance has an outdated model.
    """
    # Check if we need to reinitialize due to model change
    if hasattr(get_cohere_client, "_instance"):
        instance = get_cohere_client._instance
        deprecated_models = ["command-r-plus", "command-r", "command-nightly"]
        if instance.model in deprecated_models:
            logger.info("Reinitializing Cohere client with updated model")
            delattr(get_cohere_client, "_instance")

    if not hasattr(get_cohere_client, "_instance"):
        get_cohere_client._instance = CohereClient()
    return get_cohere_client._instance


def reset_cohere_client() -> None:
    """Reset the singleton Cohere client instance.

    Useful for testing or when configuration changes.
    """
    if hasattr(get_cohere_client, "_instance"):
        delattr(get_cohere_client, "_instance")
        logger.info("Cohere client singleton reset")



