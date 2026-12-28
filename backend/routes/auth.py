
from fastapi import APIRouter, Depends

from backend.schemas.auth import (
    UserRegister,
    UserLogin,
    RefreshRequest,
    TokenResponse
)

from backend.services.auth_service import (
    register_user,
    login_user,
    refresh_user_tokens,
    logout_user
)

from backend.dependencies.auth import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# User registration
@router.post("/register")
def register(request: UserRegister):

    return register_user(
        name=request.name,
        email=request.email,
        password=request.password
    )


# User login
@router.post("/login", response_model=TokenResponse)
def login(request: UserLogin):

    return login_user(
        email=request.email,
        password=request.password
    )


# Refresh access and refresh tokens
@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(request: RefreshRequest):

    return refresh_user_tokens(
        request.refresh_token
    )


# User logout
@router.post("/logout")
def logout(request: RefreshRequest):

    return logout_user(
        request.refresh_token
    )


# Get currently authenticated user
@router.get("/me")
def get_me(
    current_user: str = Depends(get_current_user)
):

    return {
        "message": "Authentication successful.",
        "user_id": current_user
    }
