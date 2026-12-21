
from datetime import datetime
from sqlalchemy.orm import Session
from app.models.permission import Permission
from datetime import datetime, timedelta, timezone

from app.models.api_key import APIKey
from app.repositories import api_key_repository
from app.core.api_key_security import (
    generate_api_key,
    hash_api_key
)



def create_api_key(
    db,
    name,
    expires_in_days,
    permissions=None
):
    raw_api_key = generate_api_key()
    key_hash = hash_api_key(raw_api_key)

    # Calculate expiry automatically
    expires_at = (
        datetime.now(timezone.utc)
        + timedelta(days=expires_in_days)
    )

    # Fetch actual permission records from database
    permission_records = []

    if permissions:
        permission_records = (
            db.query(Permission)
            .filter(Permission.name.in_(permissions))
            .all()
        )

        found_names = {p.name for p in permission_records}
        missing_names = set(permissions) - found_names

        if missing_names:
            raise ValueError(
                f"Unknown permissions: {', '.join(sorted(missing_names))}"
            )

    api_key_data = {
        "name": name,
        "key_hash": key_hash,
        "expires_at": expires_at,
        "permissions": permission_records
    }

    api_key_record = api_key_repository.create_api_key(
        db=db,
        api_key_data=api_key_data
    )

    return raw_api_key, api_key_record



# VALIDATE API KEY
def validate_api_key(
    db: Session,
    provided_key: str
) -> APIKey | None:

    key_hash = hash_api_key(provided_key)

    api_key_record = api_key_repository.get_api_key_by_hash(
        db=db,
        key_hash=key_hash
    )

    if api_key_record is None:
        return None

    if not api_key_record.is_active:
        return None

    if (
        api_key_record.expires_at is not None
        and api_key_record.expires_at <= datetime.now(
            api_key_record.expires_at.tzinfo
        )
    ):
        return None

    return api_key_record


# GET ALL API KEYS
def get_all_api_keys(
    db: Session
) -> list[APIKey]:

    return api_key_repository.get_all_api_keys(db=db)


# GET API KEY BY ID
def get_api_key_by_id(
    db: Session,
    api_key_id: int
) -> APIKey | None:

    return api_key_repository.get_api_key_by_id(
        db=db,
        api_key_id=api_key_id
    )




# UPDATE API KEY
def update_api_key(
    db: Session,
    api_key_id: int,
    update_data: dict
) -> APIKey | None:

    api_key_record = api_key_repository.get_api_key_by_id(
        db=db,
        api_key_id=api_key_id
    )

    if api_key_record is None:
        return None

    # Make a copy so the original input is not modified
    update_data = update_data.copy()

    # Convert permission names into database Permission objects
    if "permissions" in update_data:

        requested_permissions = update_data["permissions"] or []

        permission_records = (
            db.query(Permission)
            .filter(Permission.name.in_(requested_permissions))
            .all()
            if requested_permissions
            else []
        )

        found_names = {
            permission.name
            for permission in permission_records
        }

        missing_names = (
            set(requested_permissions) - found_names
        )

        if missing_names:
            raise ValueError(
                f"Unknown permissions: {', '.join(sorted(missing_names))}"
            )

        # Replace the existing permission assignments
        update_data["permissions"] = permission_records

    return api_key_repository.update_api_key(
        db=db,
        api_key_record=api_key_record,
        update_data=update_data
    )


# REVOKE API KEY
def revoke_api_key(
    db: Session,
    api_key_id: int
) -> APIKey | None:

    api_key_record = api_key_repository.get_api_key_by_id(
        db=db,
        api_key_id=api_key_id
    )

    if api_key_record is None:
        return None

    if not api_key_record.is_active:
        return api_key_record

    return api_key_repository.revoke_api_key(
        db=db,
        api_key_record=api_key_record
    )
