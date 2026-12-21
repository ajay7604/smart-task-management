
from sqlalchemy.orm import Session

from app.models.api_key import APIKey


# CREATE API KEY
def create_api_key(
    db: Session,
    api_key_data: dict
) -> APIKey:

    new_api_key = APIKey(**api_key_data)

    try:
        db.add(new_api_key)
        db.commit()
        db.refresh(new_api_key)

        return new_api_key

    except Exception:
        db.rollback()
        raise


# GET API KEY BY HASH
def get_api_key_by_hash(
    db: Session,
    key_hash: str
) -> APIKey | None:

    return (
        db.query(APIKey)
        .filter(APIKey.key_hash == key_hash)
        .first()
    )


# GET ALL API KEYS
def get_all_api_keys(
    db: Session
) -> list[APIKey]:

    return (
        db.query(APIKey)
        .order_by(APIKey.created_at.desc())
        .all()
    )


# GET API KEY BY ID
def get_api_key_by_id(
    db: Session,
    api_key_id: int
) -> APIKey | None:

    return (
        db.query(APIKey)
        .filter(APIKey.id == api_key_id)
        .first()
    )


# UPDATE API KEY
def update_api_key(
    db: Session,
    api_key_record: APIKey,
    update_data: dict
) -> APIKey:

    try:
        for field, value in update_data.items():
            setattr(api_key_record, field, value)

        db.commit()
        db.refresh(api_key_record)

        return api_key_record

    except Exception:
        db.rollback()
        raise


# REVOKE API KEY
def revoke_api_key(
    db: Session,
    api_key_record: APIKey
) -> APIKey:

    try:
        api_key_record.is_active = False

        db.commit()
        db.refresh(api_key_record)

        return api_key_record

    except Exception:
        db.rollback()
        raise
