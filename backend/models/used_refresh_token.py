
import uuid

from sqlalchemy import (
    Column,
    String,
    DateTime,
    ForeignKey,
    UniqueConstraint,
    text
)

from sqlalchemy.dialects.postgresql import UUID

from backend.database.connection import Base


class UsedRefreshToken(Base):

    __tablename__ = "used_refresh_tokens"

    __table_args__ = (
        UniqueConstraint(
            "session_id",
            "token_id",
            name="used_refresh_tokens_session_id_token_id_key"
        ),
    )

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    session_id = Column(
        UUID(as_uuid=True),
        ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False
    )

    token_id = Column(
        String(255),
        nullable=False
    )

    used_at = Column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP")
    )
