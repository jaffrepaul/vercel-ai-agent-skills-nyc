import os
import time
from openai import OpenAI
from sqlalchemy.orm import Session
import sentry_sdk
from sentry_sdk import logger as sentry_logger
from app.models import Task


client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def categorize_task(task: Task) -> str:
    sentry_logger.info("Categorizing task", task_id=task.id, task_title=task.title)
    start_time = time.time()

    prompt = f"""Categorize the following task into one of these categories:
    - Work
    - Personal
    - Shopping
    - Health
    - Finance
    - Learning
    - Other

    Task Title: {task.title}
    Task Description: {task.description or 'No description'}

    Respond with ONLY the category name, nothing else."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=20,
    )

    duration_ms = (time.time() - start_time) * 1000
    category = response.choices[0].message.content.strip()

    # Track metrics
    sentry_sdk.metrics.count("ai.categorization.count", 1, attributes={"category": category})
    sentry_sdk.metrics.distribution("ai.categorization.duration", duration_ms, unit="millisecond")

    sentry_logger.info("Task categorized", task_id=task.id, category=category)
    return category


def generate_suggestions(db: Session, count: int = 3) -> list[str]:
    sentry_logger.info("Generating task suggestions", requested_count=count)
    start_time = time.time()

    existing_tasks = db.query(Task).limit(10).all()
    task_list = "\n".join([f"- {t.title}" for t in existing_tasks]) or "No existing tasks"

    prompt = f"""Based on these existing tasks:
{task_list}

Suggest {count} new tasks that would complement or follow up on these.
Format: Return only the task titles, one per line, no numbering or bullets."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
    )

    duration_ms = (time.time() - start_time) * 1000
    suggestions = response.choices[0].message.content.strip().split("\n")
    result = [s.strip() for s in suggestions if s.strip()][:count]

    # Track metrics
    sentry_sdk.metrics.count("ai.suggestions.count", 1)
    sentry_sdk.metrics.distribution("ai.suggestions.duration", duration_ms, unit="millisecond")
    sentry_sdk.metrics.gauge("ai.suggestions.returned", len(result))

    sentry_logger.info("Suggestions generated", suggestion_count=len(result))
    return result


def analyze_productivity(db: Session) -> dict:
    sentry_logger.info("Analyzing productivity")

    tasks = db.query(Task).all()
    completed = [t for t in tasks if t.completed]

    sentry_logger.debug("Productivity data fetched", total_tasks=len(tasks), completed_tasks=len(completed))

    # INTENTIONAL BUG: ZeroDivisionError when task list is empty
    completion_rate = len(completed) / len(tasks) * 100

    categories = {}
    for task in tasks:
        cat = task.category or "Uncategorized"
        categories[cat] = categories.get(cat, 0) + 1

    # Track metrics
    sentry_sdk.metrics.count("ai.productivity.count", 1)
    sentry_sdk.metrics.gauge("tasks.total", len(tasks))
    sentry_sdk.metrics.gauge("tasks.completed", len(completed))
    sentry_sdk.metrics.gauge("tasks.completion_rate", completion_rate, unit="percent")

    sentry_logger.info("Productivity analysis complete", completion_rate=f"{completion_rate:.1f}%")

    return {
        "total_tasks": len(tasks),
        "completed_tasks": len(completed),
        "completion_rate": f"{completion_rate:.1f}%",
        "tasks_by_category": categories,
    }


def generate_report(db: Session, delay_seconds: int = 10) -> dict:
    """Generate a comprehensive report with artificial delay to simulate slow AI response."""
    sentry_logger.info("Generating comprehensive report", delay_seconds=delay_seconds)
    start_time = time.time()

    tasks = db.query(Task).all()

    # INTENTIONAL BUG: Simulate slow/timeout AI response
    # This artificially delays the response to demonstrate timeout handling
    sentry_logger.info("Simulating slow AI processing...")
    time.sleep(delay_seconds)  # This will cause timeout errors for long delays

    prompt = f"""Generate a comprehensive productivity report for the following tasks:
{chr(10).join([f"- {t.title} (completed: {t.completed}, category: {t.category or 'None'})" for t in tasks])}

Include insights about productivity patterns, suggestions for improvement, and a summary."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )

    duration_ms = (time.time() - start_time) * 1000
    report = response.choices[0].message.content.strip()

    sentry_sdk.metrics.count("ai.report.count", 1)
    sentry_sdk.metrics.distribution("ai.report.duration", duration_ms, unit="millisecond")

    sentry_logger.info("Report generated", duration_ms=duration_ms)

    return {
        "report": report,
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "task_count": len(tasks),
        "duration_ms": duration_ms,
    }


def auto_generate_tasks(db: Session, count: int = 3) -> list[dict]:
    """Auto-generate tasks with intentional JSON parsing bug."""
    sentry_logger.info("Auto-generating tasks", count=count)
    start_time = time.time()

    existing_tasks = db.query(Task).limit(5).all()
    task_context = "\n".join([f"- {t.title}" for t in existing_tasks]) or "No existing tasks"

    # INTENTIONAL BUG: Prompt that sometimes returns malformed JSON
    prompt = f"""Based on these existing tasks:
{task_context}

Generate {count} new tasks. Return them as a JSON array with objects containing "title" and "description" fields.
Example: [{{"title": "Task 1", "description": "Description 1"}}]

IMPORTANT: Return ONLY the JSON array, no other text.
Sometimes include markdown formatting like ```json to test parser robustness."""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500,
    )

    raw_content = response.choices[0].message.content.strip()

    sentry_logger.debug("Raw AI response for task generation", raw_content=raw_content[:200])

    # INTENTIONAL BUG: No proper JSON cleaning - will fail on markdown code blocks
    # The AI sometimes returns ```json\n[...]\n``` which breaks json.loads()
    import json
    tasks_data = json.loads(raw_content)  # This will raise SyntaxError/JSONDecodeError

    duration_ms = (time.time() - start_time) * 1000
    sentry_sdk.metrics.count("ai.auto_generate.count", 1)
    sentry_sdk.metrics.distribution("ai.auto_generate.duration", duration_ms, unit="millisecond")

    sentry_logger.info("Tasks auto-generated", count=len(tasks_data))
    return tasks_data
