
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.database.connection import get_db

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
def register(
    request: UserRegister,
    db: Session = Depends(get_db)
):

    return register_user(
        name=request.name,
        email=request.email,
        password=request.password,
        db=db
    )


# User login
@router.post("/login", response_model=TokenResponse)
def login(
    request: UserLogin,
    db: Session = Depends(get_db)
):

    return login_user(
        email=request.email,
        password=request.password,
        db=db
    )


# Refresh access and refresh tokens
@router.post("/refresh", response_model=TokenResponse)
def refresh_tokens(
    request: RefreshRequest,
    db: Session = Depends(get_db)
):

    return refresh_user_tokens(
        refresh_token=request.refresh_token,
        db=db
    )


# User logout
@router.post("/logout")
def logout(
    request: RefreshRequest,
    db: Session = Depends(get_db)
):

    return logout_user(
        refresh_token=request.refresh_token,
        db=db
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
