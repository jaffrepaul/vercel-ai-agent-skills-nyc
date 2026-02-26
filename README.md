# AI Task Manager Demo

A full-stack task manager with AI features to demonstrate Sentry agent skills.

## Tech Stack

- **Frontend**: React 19 + Vite + TypeScript
- **Backend**: FastAPI (Python)
- **AI**: OpenAI GPT-4o-mini
- **Database**: SQLite

## Quick Start

### 1. Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your OPENAI_API_KEY
uvicorn app.main:app --reload
```

### 2. Frontend Setup

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

### 3. Open the App

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Sentry Skills Demo

After the basic app is running, use these skills to add Sentry integration:

| Step | Skill | Action |
|------|-------|--------|
| 1 | `sentry-react-setup` | "Add Sentry to my React app" |
| 2 | `sentry-python-setup` | "Set up Sentry in my FastAPI backend" |
| 3 | `sentry-setup-tracing` | "Enable distributed tracing" |
| 4 | `sentry-setup-logging` | "Add structured logging with Sentry" |
| 5 | `sentry-setup-ai-monitoring` | "Monitor my OpenAI calls" |
| 6 | `sentry-setup-metrics` | "Track custom metrics" |

## Intentional Bugs (for demo)

These bugs exist to demonstrate `sentry-fix-issues`:

| Location | Bug | Trigger |
|----------|-----|---------|
| `task_service.py:get_task_by_id` | AttributeError | GET /tasks/999 |
| `ai_service.py:analyze_productivity` | ZeroDivisionError | GET /ai/productivity (with no tasks) |
| `TaskCard.tsx:handleTaskClick` | TypeError | Click task with no category |

## API Endpoints

### Tasks
- `GET /tasks` - List all tasks
- `GET /tasks/{id}` - Get task by ID
- `POST /tasks` - Create task
- `PATCH /tasks/{id}` - Update task
- `DELETE /tasks/{id}` - Delete task

### AI
- `POST /ai/categorize` - Auto-categorize a task
- `POST /ai/suggestions` - Get task suggestions
- `GET /ai/productivity` - Get productivity stats
