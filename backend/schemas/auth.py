
from pydantic import BaseModel, Field, EmailStr


# User registration request
class UserRegister(BaseModel):

    name: str = Field(
        ...,
        min_length=2,
        max_length=100
    )

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=72
    )


# User login request
class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        ...,
        min_length=8,
        max_length=72
    )


# Refresh token request
class RefreshRequest(BaseModel):

    refresh_token: str = Field(
        ...,
        min_length=1
    )


# Authentication response
class TokenResponse(BaseModel):

    access_token: str
    refresh_token: str
    token_type: str = "bearer"

