
import secrets

from fastapi import (
    Security,
    HTTPException,
    status
)
from fastapi.security import APIKeyHeader

from app.core.config import settings



admin_key_header = APIKeyHeader(
    name="X-Admin-Key",
    scheme_name="AdminAPIKey",
    auto_error=False
)



def get_admin_access(
    admin_key: str | None = Security(admin_key_header)
):
    if not admin_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Admin API key is missing"
        )

    if not secrets.compare_digest(
        admin_key,
        settings.ADMIN_API_KEY
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Invalid admin API key"
        )

    return True
