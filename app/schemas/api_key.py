from datetime import datetime
from pydantic import BaseModel, Field, field_validator

class APIKeyCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    permissions: list[str] = Field(default_factory=list)
    expires_in_days: int = Field(ge=1, le=365)


class APIKeyResponse(BaseModel):
    id: int
    name: str
    is_active: bool
    permissions: list[str]
    created_at: datetime
    expires_at: datetime | None

    @field_validator("permissions", mode="before")
    @classmethod
    def extract_permission_names(cls, value):
        return [
            permission.name if hasattr(permission, "name") else permission
            for permission in value
        ]

    model_config = {"from_attributes": True}



class APIKeyCreatedResponse(APIKeyResponse):

    api_key: str


class APIKeyUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=100
    )

    permissions: list[str] | None = None
