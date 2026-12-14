
import pytest
from pydantic import ValidationError

from app.schemas.task import (
    TaskCreate,
    TaskUpdate
)


def test_create_task_success():

    task = TaskCreate(
        title="Learn FastAPI",
        description="Build CRUD APIs",
        status="todo",
        priority="high"
    )

    assert task.title == "Learn FastAPI"
    assert task.status == "todo"
    assert task.priority == "high"


def test_default_values():

    task = TaskCreate(
        title="Learn Python"
    )

    assert task.status == "backlog"
    assert task.priority == "medium"


def test_empty_title_rejected():

    with pytest.raises(ValidationError):
        TaskCreate(title="   ")


def test_invalid_status_rejected():

    with pytest.raises(ValidationError):
        TaskCreate(
            title="Learn Python",
            status="working"
        )


def test_update_only_priority():

    task = TaskUpdate(priority="high")

    data = task.model_dump(exclude_unset=True)

    assert data == {"priority": "high"}


def test_update_description_to_none():

    task = TaskUpdate(description=None)

    data = task.model_dump(exclude_unset=True)

    assert data == {"description": None}
