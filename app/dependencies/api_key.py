
from fastapi import Depends, Security, HTTPException, status
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.services.api_key_service import validate_api_key


api_key_header = APIKeyHeader(
    name="X-API-Key",
    scheme_name="ServiceAPIKey",
    auto_error=False
)


def get_valid_api_key(
    api_key: str | None = Security(api_key_header),
    db: Session = Depends(get_db)
):
    if not api_key:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key is missing"
        )

    api_key_record = validate_api_key(
        db=db,
        provided_key=api_key
    )

    if api_key_record is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired API key"
        )

    return api_key_record


def require_permission(required_permission: str):

    def permission_checker(
        api_key_record=Depends(get_valid_api_key)
    ):
        # Extract permission names from Permission objects
        permission_names = {
            permission.name
            for permission in api_key_record.permissions
        }

        # Check whether the API key has the required permission
        if required_permission not in permission_names:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You don't have permission to perform this action"
            )

        return api_key_record

    return permission_checker
