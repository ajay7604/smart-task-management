from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.database import get_db
from app.dependencies.admin_auth import get_admin_access

from app.schemas.api_key import (
    APIKeyCreate,
    APIKeyResponse,
    APIKeyCreatedResponse,
    APIKeyUpdate
)

from app.services import api_key_service


router = APIRouter(
    prefix="/api/v1/api-keys",
    tags=["API Key Management"],
    dependencies=[Depends(get_admin_access)]
)


# CREATE API KEY
@router.post(
    "/",
    response_model=APIKeyCreatedResponse,
    status_code=status.HTTP_201_CREATED
)
def create_new_api_key(
    key_data: APIKeyCreate,
    db: Session = Depends(get_db)
):
    try:
        raw_key, key_record = api_key_service.create_api_key(
            db=db,
            name=key_data.name,
            expires_in_days=key_data.expires_in_days,
            permissions=key_data.permissions
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    return {
        **key_record.__dict__,
        "api_key": raw_key
    }

# GET ALL API KEYS
@router.get(
    "/",
    response_model=list[APIKeyResponse],
    status_code=status.HTTP_200_OK
)
def get_all_api_keys(
    db: Session = Depends(get_db)
):
    return api_key_service.get_all_api_keys(db=db)


# GET API KEY BY ID
@router.get(
    "/{api_key_id}",
    response_model=APIKeyResponse,
    status_code=status.HTTP_200_OK
)
def get_api_key(
    api_key_id: int,
    db: Session = Depends(get_db)
):
    api_key_record = api_key_service.get_api_key_by_id(
        db=db,
        api_key_id=api_key_id
    )

    if api_key_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )

    return api_key_record


# UPDATE API KEY
@router.patch(
    "/{api_key_id}",
    response_model=APIKeyResponse,
    status_code=status.HTTP_200_OK
)
def update_api_key(
    api_key_id: int,
    key_data: APIKeyUpdate,
    db: Session = Depends(get_db)
):
    update_data = key_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No update data provided"
        )

    try:
        api_key_record = api_key_service.update_api_key(
            db=db,
            api_key_id=api_key_id,
            update_data=update_data
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(error)
        )

    if api_key_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )

    return api_key_record

# REVOKE API KEY
@router.delete(
    "/{api_key_id}",
    response_model=APIKeyResponse,
    status_code=status.HTTP_200_OK
)
def revoke_api_key(
    api_key_id: int,
    db: Session = Depends(get_db)
):
    api_key_record = api_key_service.revoke_api_key(
        db=db,
        api_key_id=api_key_id
    )

    if api_key_record is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="API key not found"
        )

    return api_key_record
