from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Task
from app.schemas import AICategorizationRequest, AISuggestionsRequest
from app.services import ai_service

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/categorize")
def categorize_task(request: AICategorizationRequest, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == request.task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")

    category = ai_service.categorize_task(task)

    # Update the task with the new category
    task.category = category
    db.commit()

    return {"task_id": task.id, "category": category}


@router.post("/suggestions")
def get_suggestions(request: AISuggestionsRequest, db: Session = Depends(get_db)):
    suggestions = ai_service.generate_suggestions(db, request.count)
    return {"suggestions": suggestions}


@router.get("/productivity")
def get_productivity_analysis(db: Session = Depends(get_db)):
    # This will trigger the intentional bug when no tasks exist
    return ai_service.analyze_productivity(db)


@router.get("/report")
def generate_report(delay: int = 10, db: Session = Depends(get_db)):
    """Generate a comprehensive report with artificial delay.

    INTENTIONAL BUG: This endpoint has an artificial delay that will cause
    timeout errors for high delay values. Use delay=10 or higher to trigger.
    """
    return ai_service.generate_report(db, delay_seconds=delay)


@router.post("/auto-generate")
def auto_generate_tasks(count: int = 3, db: Session = Depends(get_db)):
    """Auto-generate tasks using AI.

    INTENTIONAL BUG: The AI response parsing doesn't handle markdown code blocks,
    causing JSON parsing errors when the AI wraps its response in ```json blocks.
    """
    return ai_service.auto_generate_tasks(db, count=count)
