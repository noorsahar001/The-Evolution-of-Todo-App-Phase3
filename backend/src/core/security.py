"""JWT token creation and verification.

Per FR-005: System MUST issue a JWT token upon successful login.
Per FR-006: System MUST store JWT in httpOnly cookie.
Per FR-017: All task endpoints MUST require valid JWT authentication.
Per Constitution VII: JWT Validation - Every request MUST validate the JWT token.
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from jose import JWTError, jwt

from .config import settings


def _truncate_password(password: str) -> bytes:
    """Safely truncate password to 72 bytes for bcrypt.

    bcrypt has a 72-byte limit. This function truncates at byte boundaries
    without breaking multi-byte UTF-8 characters.

    Args:
        password: Plain text password

    Returns:
        Password as bytes, truncated to 72 bytes max
    """
    password_bytes = password.encode("utf-8")
    if len(password_bytes) <= 72:
        return password_bytes
    # Truncate to 72 bytes, then decode/re-encode to avoid breaking UTF-8
    truncated = password_bytes[:72]
    # Find the last valid UTF-8 boundary
    while truncated:
        try:
            truncated.decode("utf-8")
            break
        except UnicodeDecodeError:
            truncated = truncated[:-1]
    return truncated


def hash_password(password: str) -> str:
    """Hash a password using bcrypt.

    Args:
        password: Plain text password

    Returns:
        Hashed password string
    """
    password_bytes = _truncate_password(password)
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against its hash.

    Args:
        plain_password: Plain text password to verify
        hashed_password: Stored hashed password

    Returns:
        True if password matches, False otherwise
    """
    password_bytes = _truncate_password(plain_password)
    hashed_bytes = hashed_password.encode("utf-8")
    try:
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False


def create_access_token(user_id: int) -> str:
    """Create a JWT access token for a user.

    Args:
        user_id: The user's database ID

    Returns:
        Encoded JWT token string
    """
    expire = datetime.now(timezone.utc) + timedelta(
        hours=settings.jwt_expiration_hours
    )
    to_encode = {
        "sub": str(user_id),
        "exp": expire,
    }
    encoded_jwt = jwt.encode(
        to_encode,
        settings.jwt_secret,
        algorithm=settings.jwt_algorithm,
    )
    return encoded_jwt


def verify_token(token: str) -> Optional[int]:
    """Verify a JWT token and extract the user ID.

    Per Constitution VII: Backend MUST NOT trust any user ID from frontend;
    extract from JWT only.

    Args:
        token: JWT token string

    Returns:
        User ID if token is valid, None otherwise
    """
    try:
        payload = jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            return None
        return int(user_id_str)
    except (JWTError, ValueError):
        return None
