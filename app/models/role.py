# app/models/role.py
from pydantic import BaseModel, Field
from typing import Optional, Any


class RoleRequest(BaseModel):
    role_id: int = Field(..., description="Role ID to query")

    model_config = {"json_schema_extra": {"example": {"role_id": 1}}}


class RoleInsertRequest(BaseModel):
    role_name:     str           = Field(...,  description="Role name",         max_length=100)
    access_rights: str           = Field(...,  description="Access rights text/JSON")
    is_admin:      bool          = Field(...,  description="Admin role flag")
    remarks:       Optional[str] = Field(None, description="Optional remarks",  max_length=250)

    model_config = {
        "json_schema_extra": {
            "example": {
                "role_name":     "Hub Manager",
                "access_rights": '{"orders": true, "reports": true}',
                "is_admin":      False,
                "remarks":       "Hub manager with order access"
            }
        }
    }


class RoleUpdateRequest(BaseModel):
    role_id:       int           = Field(...,  description="Role ID to update")
    role_name:     str           = Field(...,  description="Role name",         max_length=100)
    access_rights: str           = Field(...,  description="Access rights text/JSON")
    is_admin:      bool          = Field(...,  description="Admin role flag")
    remarks:       Optional[str] = Field(None, description="Optional remarks",  max_length=250)

    model_config = {
        "json_schema_extra": {
            "example": {
                "role_id":       1,
                "role_name":     "Hub Manager",
                "access_rights": '{"orders": true, "reports": true}',
                "is_admin":      False,
                "remarks":       "Updated hub manager role"
            }
        }
    }


class RoleDeleteRequest(BaseModel):
    role_id: int = Field(..., description="Role ID to delete")

    model_config = {"json_schema_extra": {"example": {"role_id": 1}}}


class RoleResponse(BaseModel):
    success:     bool
    status_code: Optional[int] = None
    message:     Optional[str] = None
    data:        Optional[Any] = None
