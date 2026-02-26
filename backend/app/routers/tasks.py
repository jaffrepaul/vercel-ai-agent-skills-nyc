from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.schemas import TaskCreate, TaskUpdate, TaskResponse
from app.services import task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


class BulkDeleteRequest(BaseModel):
    task_ids: list[int]


@router.get("", response_model=list[TaskResponse])
def list_tasks(db: Session = Depends(get_db)):
    return task_service.get_all_tasks(db)


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(task_id: int, db: Session = Depends(get_db)):
    # This will trigger the intentional bug when task doesn't exist
    return task_service.get_task_by_id(db, task_id)


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(task_data: TaskCreate, db: Session = Depends(get_db)):
    return task_service.create_task(db, task_data)


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, task_data: TaskUpdate, db: Session = Depends(get_db)):
    task = task_service.update_task(db, task_id, task_data)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.delete("/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    success = task_service.delete_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")


@router.post("/{task_id}/duplicate", response_model=TaskResponse, status_code=201)
def duplicate_task(task_id: int, db: Session = Depends(get_db)):
    """Duplicate a task.

    INTENTIONAL BUG: Will trigger IntegrityError due to unique constraint on title.
    """
    task = task_service.duplicate_task(db, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@router.post("/bulk-delete")
def bulk_delete_tasks(request: BulkDeleteRequest, db: Session = Depends(get_db)):
    """Delete multiple tasks at once.

    Returns which tasks were deleted and which failed.
    """
    return task_service.bulk_delete_tasks(db, request.task_ids)
