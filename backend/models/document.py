
import uuid

from sqlalchemy import (
    Column,
    String,
    Text,
    BigInteger,
    DateTime,
    ForeignKey,
    text
)
from sqlalchemy.dialects.postgresql import UUID

from backend.database.connection import Base


class Document(Base):

    __tablename__ = "documents"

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

    filename = Column(
        String(255),
        nullable=False
    )

    file_path = Column(
        Text,
        nullable=False
    )

    file_type = Column(
        String(20),
        nullable=False
    )

    file_size_bytes = Column(
        BigInteger,
        nullable=False
    )

    characters_extracted = Column(
        BigInteger,
        default=0,
        server_default=text("0")
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=text("CURRENT_TIMESTAMP")
    )
