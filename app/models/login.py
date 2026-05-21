# app/models/login.py
from pydantic import BaseModel, Field
from typing import Optional


class LoginRequest(BaseModel):
    username: str = Field(..., description="Username")
    password: str = Field(..., description="Password")

    model_config = {
        "json_schema_extra": {
            "example": {"username": "admin", "password": "admin123"}
        }
    }


class TokenData(BaseModel):
    access_token:  str = Field(..., description="JWT access token")
    refresh_token: str = Field(..., description="JWT refresh token")
    token_type:    str = Field(default="bearer")
    expires_in:    int = Field(..., description="Access token expiry in seconds")


class LoginResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    data:    Optional[dict] = None
    tokens:  Optional[TokenData] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str = Field(..., description="Refresh token")

    model_config = {
        "json_schema_extra": {
            "example": {"refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."}
        }
    }


class RefreshTokenResponse(BaseModel):
    success: bool
    message: Optional[str] = None
    tokens:  Optional[TokenData] = None
