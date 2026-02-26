from sqlalchemy.orm import Session
import sentry_sdk
from sentry_sdk import logger as sentry_logger
from app.models import Task
from app.schemas import TaskCreate, TaskUpdate


def get_all_tasks(db: Session) -> list[Task]:
    return db.query(Task).all()


def get_task_by_id(db: Session, task_id: int) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    # INTENTIONAL BUG: Accessing attribute without None check
    # This will raise AttributeError when task doesn't exist
    _ = task.title
    return task


def create_task(db: Session, task_data: TaskCreate) -> Task:
    sentry_logger.info("Creating task", task_title=task_data.title)

    task = Task(
        title=task_data.title,
        description=task_data.description,
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    sentry_sdk.metrics.count("tasks.created", 1)

    sentry_logger.info("Task created", task_id=task.id, task_title=task.title)
    return task


def update_task(db: Session, task_id: int, task_data: TaskUpdate) -> Task | None:
    sentry_logger.info("Updating task", task_id=task_id)

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        sentry_logger.warn("Task not found for update", task_id=task_id)
        return None

    update_data = task_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(task, field, value)

    db.commit()
    db.refresh(task)

    sentry_sdk.metrics.count("tasks.updated", 1)
    if "completed" in update_data and update_data["completed"]:
        sentry_sdk.metrics.count("tasks.completed_action", 1)

    sentry_logger.info("Task updated", task_id=task.id, updated_fields=list(update_data.keys()))
    return task


def delete_task(db: Session, task_id: int) -> bool:
    sentry_logger.info("Deleting task", task_id=task_id)

    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        sentry_logger.warn("Task not found for deletion", task_id=task_id)
        return False

    db.delete(task)
    db.commit()

    sentry_sdk.metrics.count("tasks.deleted", 1)

    sentry_logger.info("Task deleted", task_id=task_id)
    return True


def duplicate_task(db: Session, task_id: int) -> Task:
    """Duplicate a task with the same title.

    INTENTIONAL BUG: This will cause an IntegrityError if we add a unique
    constraint on title, demonstrating database constraint violations.
    """
    sentry_logger.info("Duplicating task", task_id=task_id)

    original = db.query(Task).filter(Task.id == task_id).first()
    if not original:
        sentry_logger.warn("Task not found for duplication", task_id=task_id)
        return None

    # INTENTIONAL BUG: Create duplicate with EXACT same title
    # This will fail if there's a unique constraint on title
    duplicate = Task(
        title=original.title,  # Same title - will violate unique constraint
        description=f"[DUPLICATE] {original.description or ''}",
        category=original.category,
        completed=False,
    )

    db.add(duplicate)
    # INTENTIONAL BUG: No try/except around commit - IntegrityError will propagate
    db.commit()
    db.refresh(duplicate)

    sentry_sdk.metrics.count("tasks.duplicated", 1)
    sentry_logger.info("Task duplicated", original_id=task_id, new_id=duplicate.id)

    return duplicate


def bulk_delete_tasks(db: Session, task_ids: list[int]) -> dict:
    """Delete multiple tasks at once.

    Returns a dict with successful and failed deletions.
    """
    sentry_logger.info("Bulk deleting tasks", task_ids=task_ids)

    results = {"deleted": [], "failed": []}

    for task_id in task_ids:
        task = db.query(Task).filter(Task.id == task_id).first()
        if task:
            db.delete(task)
            results["deleted"].append(task_id)
        else:
            results["failed"].append(task_id)

    db.commit()

    sentry_sdk.metrics.count("tasks.bulk_deleted", len(results["deleted"]))
    sentry_logger.info("Bulk delete complete", deleted=len(results["deleted"]), failed=len(results["failed"]))

    return results
