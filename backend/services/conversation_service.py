
from uuid import UUID, uuid4
from datetime import datetime, timezone

from sqlalchemy.orm import Session as DBSession

from backend.models.conversation import Conversation
from backend.models.message import Message

def get_current_time():
    return datetime.now(timezone.utc).isoformat()

def generate_conversation_title(first_message: str):
    title = first_message.strip()

    if len(title) > 40:
        title = title[:37] + "..."

    return title

# Convert database conversation into dictionary
def serialize_conversation(conversation, db: DBSession):

    messages = db.query(Message).filter(
        Message.conversation_id == conversation.id
    ).order_by(Message.created_at.asc()).all()

    return {
        "id": str(conversation.id),
        "user_id": str(conversation.user_id),
        "title": conversation.title,
        "summary": conversation.summary,
        "summarized_message_count": conversation.summarized_message_count,
        "messages": [
            {
                "id": str(message.id),
                "role": message.role,
                "content": message.content,
                "created_at": message.created_at.isoformat()
            }
            for message in messages
        ],
        "created_at": conversation.created_at.isoformat(),
        "updated_at": conversation.updated_at.isoformat()
    }

# Create a new conversation
def create_conversation(
    user_id: str,
    title: str = "New Chat",
    db: DBSession = None
):

    conversation = Conversation(
        id=uuid4(),
        user_id=UUID(str(user_id)),
        title=title,
        summary="",
        summarized_message_count=0
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return serialize_conversation(conversation, db)

# Retrieve all conversations belonging to a user
def get_all_conversations(user_id: str, db: DBSession):

    conversations = db.query(Conversation).filter(
        Conversation.user_id == UUID(str(user_id))
    ).order_by(
        Conversation.updated_at.desc()
    ).all()

    return [
        serialize_conversation(conversation, db)
        for conversation in conversations
    ]

# Retrieve a particular conversation
def get_conversation(
    conversation_id: str,
    user_id: str,
    db: DBSession
):

    try:
        conversation_uuid = UUID(str(conversation_id))
        user_uuid = UUID(str(user_id))
    except (ValueError, TypeError):
        return None

    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_uuid,
        Conversation.user_id == user_uuid
    ).first()

    if conversation is None:
        return None

    return serialize_conversation(conversation, db)

# Add a message to a conversation
def add_message(
    conversation_id: str,
    user_id: str,
    role: str,
    content: str,
    db: DBSession
):

    try:
        conversation_uuid = UUID(str(conversation_id))
        user_uuid = UUID(str(user_id))
    except (ValueError, TypeError):
        return None

    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_uuid,
        Conversation.user_id == user_uuid
    ).first()

    if conversation is None:
        return None

    message = Message(
        id=uuid4(),
        conversation_id=conversation_uuid,
        role=role,
        content=content
    )

    conversation.updated_at = datetime.now(timezone.utc)

    db.add(message)
    db.commit()
    db.refresh(message)

    return {
        "id": str(message.id),
        "role": message.role,
        "content": message.content,
        "created_at": message.created_at.isoformat()
    }

# Rename a conversation
def rename_conversation(
    conversation_id: str,
    user_id: str,
    new_title: str,
    db: DBSession
):

    try:
        conversation_uuid = UUID(str(conversation_id))
        user_uuid = UUID(str(user_id))
    except (ValueError, TypeError):
        return None

    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_uuid,
        Conversation.user_id == user_uuid
    ).first()

    if conversation is None:
        return None

    conversation.title = new_title
    conversation.updated_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(conversation)

    return serialize_conversation(conversation, db)

# Delete a conversation
def delete_conversation(
    conversation_id: str,
    user_id: str,
    db: DBSession
):

    try:
        conversation_uuid = UUID(str(conversation_id))
        user_uuid = UUID(str(user_id))
    except (ValueError, TypeError):
        return False

    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_uuid,
        Conversation.user_id == user_uuid
    ).first()

    if conversation is None:
        return False

    db.delete(conversation)
    db.commit()

    return True