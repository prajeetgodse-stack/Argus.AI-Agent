
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import StreamingResponse

from backend.dependencies.auth import get_current_user
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.services.llm_service import (
    generate_response,
    generate_response_stream
)


router = APIRouter(
    prefix="/chat",
    tags=["Chat"]
)


# Normal AI response
@router.post("/", response_model=ChatResponse)
def chat_with_argus(
    request: ChatRequest,
    current_user: str = Depends(get_current_user)
):
    try:
        if not request.message.strip():
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        reply = generate_response(request.message)

        return ChatResponse(
            agent="Argus",
            reply=reply
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Argus encountered an error. Please try again."
        )


# Streaming AI response
@router.post("/stream")
def chat_with_argus_stream(
    request: ChatRequest,
    current_user: str = Depends(get_current_user)
):
    try:
        if not request.message.strip():
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        return StreamingResponse(
            generate_response_stream(request.message),
            media_type="text/plain"
        )

    except HTTPException:
        raise

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Argus encountered an error. Please try again."
        )
