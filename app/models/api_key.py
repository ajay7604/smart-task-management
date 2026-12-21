
from datetime import datetime

from sqlalchemy import (Integer,String,Boolean,DateTime,ForeignKey,Table,Column,func)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


# Association table connecting API keys and permissions
api_key_permissions = Table(
    "api_key_permissions",
    Base.metadata,
    Column(
        "api_key_id",
        Integer,
        ForeignKey("api_keys.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "permission_id",
        Integer,
        ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True
    )
)


class APIKey(Base):

    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    key_hash: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    permissions: Mapped[list["Permission"]] = relationship(
        secondary=api_key_permissions,
        back_populates="api_keys",
        lazy="selectin"
    )
