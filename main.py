
from fastapi import FastAPI

from backend.config.settings import APP_NAME, APP_VERSION

from backend.routes.chat import router as chat_router
from backend.routes.health import router as health_router
from backend.routes.conversations import router as conversations_router
from backend.routes.messages import router as messages_router
from backend.routes.auth import router as auth_router
from backend.routes.documents import router as documents_router


# Initialize FastAPI application
app = FastAPI(
    title=APP_NAME,
    version=APP_VERSION,
    description="Argus - Your Personal AI Agent"
)


# Register all API routes
app.include_router(chat_router)
app.include_router(health_router)
app.include_router(conversations_router)
app.include_router(messages_router)
app.include_router(auth_router)
app.include_router(documents_router)


# Home route
@app.get("/")
def home():
    return {
        "agent": "Argus",
        "message": "Argus backend is running successfully!",
        "status": "online"
    }
