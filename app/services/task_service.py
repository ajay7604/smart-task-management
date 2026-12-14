
from sqlalchemy.orm import Session

from app.models.task import Task
from app.schemas.task import TaskCreate

from app.repositories import task_repository


def create_task(db: Session, task_data: TaskCreate) -> Task:
    task_dict = task_data.model_dump()

    return task_repository.create_task(
        db=db,
        task_data=task_dict
    )


def get_all_tasks(db: Session) -> list[Task]:

    return task_repository.get_all_tasks(db)


def get_task_by_id(db: Session, task_id: int) -> Task | None:

    return task_repository.get_task_by_id(
        db=db,
        task_id=task_id
    )


def update_task(
    db: Session,
    task_id: int,
    task_data: dict
) -> Task | None:

    task = task_repository.get_task_by_id(
        db=db,
        task_id=task_id
    )

    if task is None:
        return None

    return task_repository.update_task(
        db=db,
        task=task,
        task_data=task_data
    )


def delete_task(db: Session, task_id: int) -> bool:

    task = task_repository.get_task_by_id(
        db=db,
        task_id=task_id
    )

    if task is None:
        return False

    task_repository.delete_task(
        db=db,
        task=task
    )

    return True
