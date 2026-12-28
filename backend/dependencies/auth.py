
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from backend.utils.token import verify_access_token
from backend.services.session_service import (
    get_session,
    is_session_active,
    update_session_activity
)


security = HTTPBearer()


# Authenticate the current user
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):

    token = credentials.credentials

    payload = verify_access_token(token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token.",
            headers={"WWW-Authenticate": "Bearer"}
        )

    user_id = payload["sub"]
    session_id = payload["sid"]

    # Retrieve the user's session
    session = get_session(session_id)

    if session is None or session["user_id"] != user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication session."
        )

    # Check whether the session is active
    if not is_session_active(session_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired due to inactivity. Please log in again."
        )

    # Update last activity
    update_session_activity(session_id)

    return user_id
