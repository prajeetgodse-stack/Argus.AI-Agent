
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


def update_conversation_summary(conversation: dict):

    messages = conversation["messages"]

    previous_summary = conversation.get("summary", "")

    summarized_count = conversation.get(
        "summarized_message_count", 0
    )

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

    # Generate updated summary
    updated_summary = generate_conversation_summary(
        previous_summary,
        older_messages
    )

    if not updated_summary:
        return previous_summary

    # Save updated summary and processing count
    conversation["summary"] = updated_summary
    conversation["summarized_message_count"] = eligible_count

    return updated_summary
