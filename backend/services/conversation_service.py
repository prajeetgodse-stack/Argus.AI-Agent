
from uuid import uuid4
from datetime import datetime, timezone


# Temporary in-memory conversation storage
conversations = {}


def get_current_time():
    return datetime.now(timezone.utc).isoformat()


def generate_conversation_title(first_message: str):
    title = first_message.strip()

    if len(title) > 40:
        title = title[:37] + "..."

    return title


def create_conversation(user_id: str, title: str = "New Chat"):
    conversation_id = str(uuid4())

    conversation = {
        "id": conversation_id,
        "user_id": user_id,
        "title": title,
        "summary": "",
        "summarized_message_count": 0,
        "messages": [],
        "created_at": get_current_time(),
        "updated_at": get_current_time()
    }

    conversations[conversation_id] = conversation

    return conversation


def get_all_conversations(user_id: str):
    return [
        conversation
        for conversation in conversations.values()
        if conversation["user_id"] == user_id
    ]


def get_conversation(conversation_id: str, user_id: str):
    conversation = conversations.get(conversation_id)

    if conversation is None:
        return None

    if conversation["user_id"] != user_id:
        return None

    return conversation


def add_message(
    conversation_id: str,
    user_id: str,
    role: str,
    content: str
):
    conversation = get_conversation(conversation_id, user_id)

    if conversation is None:
        return None

    message = {
        "id": str(uuid4()),
        "role": role,
        "content": content,
        "created_at": get_current_time()
    }

    conversation["messages"].append(message)
    conversation["updated_at"] = get_current_time()

    return message


def rename_conversation(
    conversation_id: str,
    user_id: str,
    new_title: str
):
    conversation = get_conversation(conversation_id, user_id)

    if conversation is None:
        return None

    conversation["title"] = new_title
    conversation["updated_at"] = get_current_time()

    return conversation


def delete_conversation(conversation_id: str, user_id: str):
    conversation = get_conversation(conversation_id, user_id)

    if conversation is None:
        return False

    del conversations[conversation_id]

    return True
