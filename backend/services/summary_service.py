
from sqlalchemy.orm import Session as DBSession

from backend.models.conversation import Conversation
from backend.models.message import Message

from backend.services.llm_service import generate_response


# Maximum number of recent messages retained
MAX_HISTORY_MESSAGES = 10


def generate_conversation_summary(
    previous_summary: str,
    older_messages: list
) -> str:

    if not older_messages:
        return previous_summary

    conversation_text = "\n".join(
        f"{message['role']}: {message['content']}"
        for message in older_messages
    )

    prompt = f"""
You are a conversation summarization assistant.

Update the existing conversation summary using the
new conversation messages.

Preserve important information such as:
- User preferences
- Project details
- Important decisions
- Technical information
- Unresolved tasks
- Relevant context for future questions

Do not invent information.
Avoid unnecessary details.
Keep the summary concise and useful.

Previous summary:
{previous_summary if previous_summary else "No previous summary available."}

New conversation messages:
{conversation_text}

Generate the updated summary:
"""

    summary = generate_response(prompt)

    return summary.strip()


# Update and persist conversation summary
def update_conversation_summary(
    conversation_id: str,
    user_id: str,
    db: DBSession
):

    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == user_id
    ).first()

    if conversation is None:
        return None

    messages = db.query(Message).filter(
        Message.conversation_id == conversation.id
    ).order_by(
        Message.created_at.asc()
    ).all()

    previous_summary = conversation.summary or ""

    summarized_count = conversation.summarized_message_count or 0

    # Keep the latest 10 messages outside the summary
    eligible_count = max(
        0,
        len(messages) - MAX_HISTORY_MESSAGES
    )

    # Check whether new messages need summarization
    if eligible_count <= summarized_count:
        return previous_summary

    # Select only newly eligible older messages
    older_messages = messages[
        summarized_count:eligible_count
    ]

    older_messages_data = [
        {
            "role": message.role,
            "content": message.content
        }
        for message in older_messages
    ]

    # Generate updated summary
    updated_summary = generate_conversation_summary(
        previous_summary,
        older_messages_data
    )

    if not updated_summary:
        return previous_summary

    # Save updated summary in PostgreSQL
    conversation.summary = updated_summary
    conversation.summarized_message_count = eligible_count

    db.commit()

    return updated_summary
