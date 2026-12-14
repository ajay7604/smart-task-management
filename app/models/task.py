
from datetime import datetime
from enum import Enum

from sqlalchemy import (
    Integer,
    String,
    Text,
    DateTime,
    Enum as SQLAlchemyEnum,
    func
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


# Task status
class TaskStatus(str, Enum):
    BACKLOG = "backlog"
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


# Task priority
class TaskPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Task(Base):

    __tablename__ = "tasks"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        index=True
    )

    title: Mapped[str] = mapped_column(
        String(200),
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    status: Mapped[TaskStatus] = mapped_column(
        SQLAlchemyEnum(
        TaskStatus,
        name="task_status",
        native_enum=False,
        create_constraint=True,
        values_callable=lambda enum: [e.value for e in enum]
    ),
    default=TaskStatus.BACKLOG,
    nullable=False
    )

    priority: Mapped[TaskPriority] = mapped_column(
        SQLAlchemyEnum(
        TaskPriority,
        name="task_priority",
        native_enum=False,
        create_constraint=True,
        values_callable=lambda enum: [e.value for e in enum]
    ),
    default=TaskPriority.MEDIUM,
    nullable=False
    )

    due_date: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
