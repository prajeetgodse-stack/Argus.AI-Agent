
import json

from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.dependencies.auth import get_current_user

from backend.services.conversation_service import (
    add_message,
    get_conversation,
    generate_conversation_title,
    rename_conversation
)

from backend.services.llm_service import (
    generate_response,
    generate_response_stream
)

from backend.services.summary_service import (
    update_conversation_summary,
    MAX_HISTORY_MESSAGES
)


router = APIRouter(
    prefix="/conversations",
    tags=["Messages"]
)


class MessageRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=1,
        max_length=10000
    )


def prepare_conversation_context(conversation):

    history = [
        {
            "role": msg["role"],
            "content": msg["content"]
        }
        for msg in conversation["messages"][-MAX_HISTORY_MESSAGES:]
    ]

    summary = conversation.get("summary", "")

    return history, summary


# Send a normal message
@router.post("/{conversation_id}/messages")
def send_message(
    conversation_id: str,
    request: MessageRequest,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    conversation = get_conversation(
        conversation_id,
        current_user,
        db
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    try:
        is_first_message = len(conversation["messages"]) == 0

        history, summary = prepare_conversation_context(
            conversation
        )

        add_message(
            conversation_id,
            current_user,
            "user",
            user_message,
            db
        )

        if is_first_message:
            title = generate_conversation_title(user_message)

            rename_conversation(
                conversation_id,
                current_user,
                title,
                db
            )

        ai_reply = generate_response(
            user_message,
            history,
            summary=summary
        )

        ai_message = add_message(
            conversation_id,
            current_user,
            "assistant",
            ai_reply,
            db
        )

        if ai_message is None:
            raise RuntimeError("Failed to save assistant message.")

        # Update persistent conversation summary
        update_conversation_summary(
            conversation_id,
            current_user,
            db
        )

        # Retrieve the latest conversation title
        updated_conversation = get_conversation(
            conversation_id,
            current_user,
            db
        )

        return {
            "agent": "Argus",
            "conversation_id": conversation_id,
            "conversation_title": updated_conversation["title"],
            "user_message": user_message,
            "reply": ai_reply,
            "message_id": ai_message["id"]
        }

    except HTTPException:
        raise

    except Exception as error:
        db.rollback()
        print("MESSAGE ERROR:", error)

        raise HTTPException(
            status_code=500,
            detail="Failed to process message."
        )


# Stream a message response
@router.post("/{conversation_id}/messages/stream")
def stream_message(
    conversation_id: str,
    request: MessageRequest,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    conversation = get_conversation(
        conversation_id,
        current_user,
        db
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    user_message = request.message.strip()

    if not user_message:
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty."
        )

    history, summary = prepare_conversation_context(
        conversation
    )

    is_first_message = len(conversation["messages"]) == 0

    add_message(
        conversation_id,
        current_user,
        "user",
        user_message,
        db
    )

    if is_first_message:
        title = generate_conversation_title(user_message)

        rename_conversation(
            conversation_id,
            current_user,
            title,
            db
        )

    def response_generator():

        full_response = ""

        try:
            for chunk in generate_response_stream(
                user_message,
                history,
                summary=summary
            ):

                full_response += chunk

                yield json.dumps({
                    "type": "chunk",
                    "content": chunk
                }) + "\n"

            ai_message = add_message(
                conversation_id,
                current_user,
                "assistant",
                full_response,
                db
            )

            if ai_message is None:
                raise RuntimeError("Failed to save assistant message.")

            update_conversation_summary(
                conversation_id,
                current_user,
                db
            )

            yield json.dumps({
                "type": "complete",
                "message_id": ai_message["id"]
            }) + "\n"

        except Exception as error:
            db.rollback()
            print("STREAM ERROR:", error)

            yield json.dumps({
                "type": "error",
                "message": "Argus could not complete the response."
            }) + "\n"

    return StreamingResponse(
        response_generator(),
        media_type="application/x-ndjson"
    )
