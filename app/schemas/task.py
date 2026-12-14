from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field, field_validator
from app.models.task import TaskStatus, TaskPriority


# Schema for creating a task
class TaskCreate(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200
    )

    description: str | None = None
    status: TaskStatus = TaskStatus.BACKLOG
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: datetime | None = None
    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Task title cannot be empty")

        return value


# Schema for updating a task
class TaskUpdate(BaseModel):

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=200
    )
    description: str | None = None
    status: TaskStatus | None = None
    priority: TaskPriority | None = None
    due_date: datetime | None = None
    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return value

        value = value.strip()

        if not value:
            raise ValueError("Task title cannot be empty")

        return value


# Schema for returning a task
class TaskResponse(BaseModel):

    id: int
    title: str
    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: datetime | None
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(
        from_attributes=True
    )


class TaskReplace(BaseModel):

    title: str = Field(
        min_length=1,
        max_length=200
    )

    description: str | None
    status: TaskStatus
    priority: TaskPriority
    due_date: datetime | None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:

        value = value.strip()

        if not value:
            raise ValueError("Task title cannot be empty")

        return value

