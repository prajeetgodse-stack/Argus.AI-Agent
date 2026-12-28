
from fastapi import APIRouter
from backend.config.settings import GROQ_API_KEY

router = APIRouter(
    prefix="/health",
    tags=["Health"]
)


@router.get("/")
def health_check():

    return {
        "agent": "Argus",
        "status": "online",
        "backend": "running",
        "groq_configured": bool(GROQ_API_KEY)
    }
