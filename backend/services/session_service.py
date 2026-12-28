
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from backend.config.settings import REFRESH_TOKEN_EXPIRE_DAYS


# Temporary in-memory session storage
sessions = {}


# Create a new user session
def create_session(user_id: str):

    session_id = str(uuid4())
    now = datetime.now(timezone.utc)

    session = {
        "session_id": session_id,
        "user_id": user_id,
        "created_at": now,
        "last_activity": now,
        "revoked": False,
        "used_refresh_tokens": set()
    }

    sessions[session_id] = session

    return session


# Retrieve a session
def get_session(session_id: str):

    return sessions.get(session_id)


# Check whether a session is active
def is_session_active(session_id: str):

    session = get_session(session_id)

    if session is None or session["revoked"]:
        return False

    now = datetime.now(timezone.utc)

    inactivity_limit = timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    if now - session["last_activity"] >= inactivity_limit:
        session["revoked"] = True
        return False

    return True


# Update last activity
def update_session_activity(session_id: str):

    session = get_session(session_id)

    if session is None or not is_session_active(session_id):
        return False

    session["last_activity"] = datetime.now(timezone.utc)

    return True


# Check and record refresh token usage
def use_refresh_token(session_id: str, token_id: str):

    session = get_session(session_id)

    if session is None or not is_session_active(session_id):
        return False

    if token_id in session["used_refresh_tokens"]:
        session["revoked"] = True
        return False

    session["used_refresh_tokens"].add(token_id)

    update_session_activity(session_id)

    return True


# Revoke a session (logout)
def revoke_session(session_id: str):

    session = get_session(session_id)

    if session is None:
        return False

    session["revoked"] = True

    return True
