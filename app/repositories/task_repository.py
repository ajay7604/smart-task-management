
from sqlalchemy.orm import Session

from app.models.task import Task


def create_task(db: Session, task_data: dict) -> Task:
    """Create and save a new task."""

    new_task = Task(**task_data)

    try:
        db.add(new_task)
        db.commit()
        db.refresh(new_task)
        return new_task
    except Exception:
        db.rollback()
        raise


def get_all_tasks(db: Session) -> list[Task]:
    """Retrieve all tasks."""

    return db.query(Task).order_by(Task.id).all()


def get_task_by_id(db: Session, task_id: int) -> Task | None:
    """Retrieve a task using its ID."""

    return db.get(Task, task_id)


def update_task(
    db: Session,
    task: Task,
    task_data: dict
) -> Task:
    """Update the provided task fields."""

    try:
        for key, value in task_data.items():
            setattr(task, key, value)

        db.commit()
        db.refresh(task)

        return task

    except Exception:
        db.rollback()
        raise


def delete_task(db: Session, task: Task) -> None:
    """Delete a task."""

    try:
        db.delete(task)
        db.commit()

    except Exception:
        db.rollback()
        raise
