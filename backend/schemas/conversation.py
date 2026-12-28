
from pydantic import BaseModel, Field
from typing import List, Optional


class ConversationCreate(BaseModel):
    title: str = Field(
        default="New Chat",
        min_length=1,
        max_length=100
    )


class ConversationRename(BaseModel):
    title: str = Field(
        ...,
        min_length=1,
        max_length=100
    )


class MessageResponse(BaseModel):
    id: str
    role: str
    content: str
    created_at: str


class ConversationResponse(BaseModel):
    id: str
    title: str
    messages: List[MessageResponse]
    created_at: str
    updated_at: str
