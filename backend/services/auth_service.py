
from uuid import UUID
from sqlalchemy.orm import Session as DBSession
from sqlalchemy.exc import IntegrityError
from fastapi import HTTPException, status

from backend.models.user import User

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


# Register a new user
def register_user(name: str, email: str, password: str, db: DBSession):

    email = email.lower().strip()

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )

    user = User(
        name=name.strip(),
        email=email,
        hashed_password=hash_password(password)
    )

    try:
        db.add(user)
        db.commit()
        db.refresh(user)

    except IntegrityError:
        db.rollback()

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="An account with this email already exists."
        )

    return {
        "id": str(user.id),
        "name": user.name,
        "email": user.email
    }


# Log in an existing user
def login_user(email: str, password: str, db: DBSession):

    email = email.lower().strip()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if user is None or not verify_password(
        password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password."
        )

    # Create a persistent login session
    session = create_session(str(user.id), db)

    session_id = session["session_id"]

    access_token = create_access_token(
        str(user.id),
        session_id
    )

    refresh_token = create_refresh_token(
        str(user.id),
        session_id
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }


# Refresh access and refresh tokens
def refresh_user_tokens(refresh_token: str, db: DBSession):

    payload = verify_refresh_token(refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token."
        )

    try:
        user_id = UUID(payload["sub"])
        session_id = UUID(payload["sid"])
    except (ValueError, TypeError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )

    token_id = payload["jti"]

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User account not found."
        )

    session = get_session(session_id, db)

    if (
        session is None
        or session["user_id"] != str(user_id)
        or not is_session_active(session_id, db)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session expired. Please log in again."
        )

    # Prevent reuse of an already-used refresh token
    if not use_refresh_token(session_id, token_id, db):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token has already been used or revoked."
        )

    new_access_token = create_access_token(
        str(user_id),
        str(session_id)
    )

    new_refresh_token = create_refresh_token(
        str(user_id),
        str(session_id)
    )

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }


# Log out a user and revoke their session
def logout_user(refresh_token: str, db: DBSession):

    payload = verify_refresh_token(refresh_token)

    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )

    try:
        user_id = UUID(payload["sub"])
        session_id = UUID(payload["sid"])
    except (ValueError, TypeError, KeyError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token."
        )

    session = get_session(session_id, db)

    if (
        session is None
        or session["user_id"] != str(user_id)
        or not is_session_active(session_id, db)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Session is already invalid."
        )

    revoke_session(session_id, db)

    return {
        "message": "Logged out successfully."
    }
