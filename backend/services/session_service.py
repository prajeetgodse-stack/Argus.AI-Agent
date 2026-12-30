
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy.orm import Session as DBSession
from sqlalchemy.exc import IntegrityError

from backend.config.settings import REFRESH_TOKEN_EXPIRE_DAYS

from backend.models.session import Session
from backend.models.used_refresh_token import UsedRefreshToken


# Create a new user session
def create_session(user_id: str, db: DBSession):

    now = datetime.now(timezone.utc)

    session = Session(
        id=uuid4(),
        user_id=UUID(user_id),
        created_at=now,
        last_activity=now,
        expires_at=now + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        ),
        is_active=True
    )

    db.add(session)
    db.commit()
    db.refresh(session)

    return {
        "session_id": str(session.id),
        "user_id": str(session.user_id)
    }


# Retrieve a session
def get_session(session_id: str, db: DBSession):

    try:
        session_uuid = UUID(str(session_id))
    except (ValueError, TypeError):
        return None

    session = db.query(Session).filter(
        Session.id == session_uuid
    ).first()

    if session is None:
        return None

    return {
        "session_id": str(session.id),
        "user_id": str(session.user_id),
        "created_at": session.created_at,
        "last_activity": session.last_activity,
        "revoked": not session.is_active
    }


# Check whether a session is active
def is_session_active(session_id: str, db: DBSession):

    try:
        session_uuid = UUID(str(session_id))
    except (ValueError, TypeError):
        return False

    session = db.query(Session).filter(
        Session.id == session_uuid
    ).first()

    if session is None or not session.is_active:
        return False

    now = datetime.now(timezone.utc)

    if (
        now >= session.expires_at
        or now - session.last_activity >= timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        )
    ):
        session.is_active = False
        db.commit()
        return False

    return True


# Update session activity and sliding expiry
def update_session_activity(session_id: str, db: DBSession):

    if not is_session_active(session_id, db):
        return False

    session = db.query(Session).filter(
        Session.id == UUID(str(session_id))
    ).first()

    now = datetime.now(timezone.utc)

    session.last_activity = now
    session.expires_at = now + timedelta(
        days=REFRESH_TOKEN_EXPIRE_DAYS
    )

    db.commit()

    return True


# Check and record refresh token usage
def use_refresh_token(
    session_id: str,
    token_id: str,
    db: DBSession
):

    try:
        session_uuid = UUID(str(session_id))
    except (ValueError, TypeError):
        return False

    if not is_session_active(session_uuid, db):
        return False

    token_record = UsedRefreshToken(
        id=uuid4(),
        session_id=session_uuid,
        token_id=token_id
    )

    try:
        db.add(token_record)
        db.commit()

    except IntegrityError:
        db.rollback()

        # A previously used refresh token was presented again.
        session = db.query(Session).filter(
            Session.id == session_uuid
        ).first()

        if session:
            session.is_active = False
            db.commit()

        return False

    update_session_activity(session_uuid, db)

    return True


# Revoke a session (logout)
def revoke_session(session_id: str, db: DBSession):

    try:
        session_uuid = UUID(str(session_id))
    except (ValueError, TypeError):
        return False

    session = db.query(Session).filter(
        Session.id == session_uuid
    ).first()

    if session is None:
        return False

    session.is_active = False
    db.commit()

    return True
