
from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.dependencies.api_key import require_permission
from app.dependencies.database import get_db
from app.schemas.task import (
    TaskCreate,
    TaskUpdate,
    TaskReplace,
    TaskResponse
)
from app.services import task_service


router = APIRouter(
    prefix="/api/v1/tasks",
    tags=["Tasks"]
)


# CREATE TASK
@router.post(
    "/",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED
)
def create_task(
    task_data: TaskCreate,
    db: Session = Depends(get_db),
    api_key=Depends(require_permission("tasks:create"))
):
    return task_service.create_task(
        db=db,
        task_data=task_data
    )


# GET ALL TASKS
@router.get(
    "/",
    response_model=list[TaskResponse],
    status_code=status.HTTP_200_OK
)
def get_all_tasks(
    db: Session = Depends(get_db),
    api_key=Depends(require_permission("tasks:read"))
):
    return task_service.get_all_tasks(db=db)


# GET TASK BY ID
@router.get(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK
)
def get_task_by_id(
    task_id: int,
    db: Session = Depends(get_db),
    api_key=Depends(require_permission("tasks:read"))
):
    task = task_service.get_task_by_id(
        db=db,
        task_id=task_id
    )

    if task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return task


# PARTIAL UPDATE - PATCH
@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK
)
def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: Session = Depends(get_db),
    api_key=Depends(require_permission("tasks:update"))
):
    updated_task = task_service.update_task(
        db=db,
        task_id=task_id,
        task_data=task_data.model_dump(exclude_unset=True)
    )

    if updated_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return updated_task


# FULL REPLACEMENT - PUT
@router.put(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK
)
def replace_task(
    task_id: int,
    task_data: TaskReplace,
    db: Session = Depends(get_db),
    api_key=Depends(require_permission("tasks:update"))
):
    replaced_task = task_service.update_task(
        db=db,
        task_id=task_id,
        task_data=task_data.model_dump()
    )

    if replaced_task is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return replaced_task


# DELETE TASK
@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT
)
def delete_task(
    task_id: int,
    db: Session = Depends(get_db),
    api_key=Depends(require_permission("tasks:delete"))
):
    deleted = task_service.delete_task(
        db=db,
        task_id=task_id
    )

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found"
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)
