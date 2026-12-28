
from uuid import uuid4

from fastapi import HTTPException, status

from backend.utils.security import (
    hash_password,
    verify_password
)

from backend.utils.token import (
    create_access_token,
    create_refresh_token,
    verify_refresh_token
)

from backend.services.session_service import (
    create_session,
    get_session,
    is_session_active,
    use_refresh_token,
    revoke_session
)


# Temporary in-memory user storage
users = {}


# Register a new user
def register_user(name: str, email: str, password: str):

    email = email.lower().strip()

    if email in users:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )

    user_id = str(uuid4())

    user = {
        "id": user_id,
        "name": name.strip(),
        "email": email,
        "password": hash_password(password)
    }

    users[email] = user

    return {
        "id": user_id,
        "name": user["name"],
        "email": user["email"]
    }


# Log in an existing user
def login_user(email: str, password: str):

    email = email.lower().strip()

    user = users.get(email)

    if user is None or not verify_password(
        password,
        user["password"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )

    # Create a new login session
    session = create_session(user["id"])

    session_id = session["session_id"]

    # Generate access token
    access_token = create_access_token(
        user["id"],
        session_id
    )

    # Generate refresh token
    refresh_token = create_refresh_token(
        user["id"],
        session_id
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# Refresh access and refresh tokens
def refresh_user_tokens(refresh_token: str):

    payload = verify_refresh_token(refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token."
        )

    user_id = payload["sub"]
    session_id = payload["sid"]
    token_id = payload["jti"]

    # Check whether the user exists
    user_exists = any(
        user["id"] == user_id
        for user in users.values()
    )

    if not user_exists:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found."
        )

    # Check session validity
    session = get_session(session_id)

    if (
        session is None
        or session["user_id"] != user_id
        or not is_session_active(session_id)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again."
        )

    # Prevent refresh-token reuse
    if not use_refresh_token(session_id, token_id):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has already been used or revoked."
        )

    # Generate new tokens
    new_access_token = create_access_token(
        user_id,
        session_id
    )

    new_refresh_token = create_refresh_token(
        user_id,
        session_id
    )

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


# Log out a user and revoke their session
def logout_user(refresh_token: str):

    payload = verify_refresh_token(refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )

    user_id = payload["sub"]
    session_id = payload["sid"]

    session = get_session(session_id)

    if (
        session is None
        or session["user_id"] != user_id
        or session["revoked"]
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session is already invalid."
        )

    revoke_session(session_id)

    return {
        "message": "Logged out successfully."
    }
