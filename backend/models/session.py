
import uuid

from sqlalchemy import Column, DateTime, Boolean, ForeignKey, text
from sqlalchemy.dialects.postgresql import UUID

from backend.database.connection import Base


class Session(Base):

    __tablename__ = "sessions"

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )

    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP")
    )

    last_activity = Column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP")
    )

    expires_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    is_active = Column(
        Boolean,
        default=True,
        server_default=text("TRUE")
    )
