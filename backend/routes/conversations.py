
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.dependencies.auth import get_current_user

from backend.services.conversation_service import (
    create_conversation,
    get_all_conversations,
    get_conversation,
    rename_conversation,
    delete_conversation
)

from backend.schemas.conversation import (
    ConversationCreate,
    ConversationRename,
    ConversationResponse
)


router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)


# Create a new conversation
@router.post("/", response_model=ConversationResponse)
def create_new_conversation(
    request: ConversationCreate,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return create_conversation(
        user_id=current_user,
        title=request.title,
        db=db
    )


# Get all conversations belonging to the logged-in user
@router.get("/")
def list_conversations(
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    return get_all_conversations(
        user_id=current_user,
        db=db
    )


# Retrieve a particular conversation
@router.get("/{conversation_id}", response_model=ConversationResponse)
def retrieve_conversation(
    conversation_id: str,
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

    return conversation


# Rename a conversation
@router.patch("/{conversation_id}")
def update_conversation_title(
    conversation_id: str,
    request: ConversationRename,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    conversation = rename_conversation(
        conversation_id,
        current_user,
        request.title,
        db
    )

    if conversation is None:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return conversation


# Delete a conversation
@router.delete("/{conversation_id}")
def remove_conversation(
    conversation_id: str,
    current_user: str = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    deleted = delete_conversation(
        conversation_id,
        current_user,
        db
    )

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    return {
        "message": "Conversation deleted successfully."
    }
