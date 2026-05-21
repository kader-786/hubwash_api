# app/models/user.py
from pydantic import BaseModel, Field
from typing import Optional, Any


class UserRequest(BaseModel):
    user_id: int = Field(..., description="User ID to query")

    model_config = {"json_schema_extra": {"example": {"user_id": 1}}}


class UserInsertRequest(BaseModel):
    user_name:  str           = Field(...,  description="Unique username",   max_length=100)
    password:   str           = Field(...,  description="Password")
    full_name:  str           = Field(...,  description="Full name",         max_length=150)
    email:      Optional[str] = Field(None, description="Email address",     max_length=150)
    mobile:     Optional[str] = Field(None, description="Mobile number",     max_length=20)
    role_id:    int           = Field(...,  description="Role ID")

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_name":  "jdoe",
                "password":   "secret123",
                "full_name":  "John Doe",
                "email":      "john@hubwash.com",
                "mobile":     "9876543210",
                "role_id":    1
            }
        }
    }


class UserUpdateRequest(BaseModel):
    user_id:    int           = Field(...,  description="User ID to update")
    user_name:  str           = Field(...,  description="Username",          max_length=100)
    password:   Optional[str] = Field(None, description="New password (omit to keep current)")
    full_name:  str           = Field(...,  description="Full name",         max_length=150)
    email:      Optional[str] = Field(None, description="Email address",     max_length=150)
    mobile:     Optional[str] = Field(None, description="Mobile number",     max_length=20)
    role_id:    int           = Field(...,  description="Role ID")

    model_config = {
        "json_schema_extra": {
            "example": {
                "user_id":    1,
                "user_name":  "jdoe",
                "password":   "",
                "full_name":  "John Doe",
                "email":      "john@hubwash.com",
                "mobile":     "9876543210",
                "role_id":    1
            }
        }
    }


class UserDeleteRequest(BaseModel):
    delete_user_id: int = Field(..., description="User ID to delete")

    model_config = {"json_schema_extra": {"example": {"delete_user_id": 1}}}


class UserResponse(BaseModel):
    success:     bool
    status_code: Optional[int] = None
    message:     Optional[str] = None
    data:        Optional[Any] = None
