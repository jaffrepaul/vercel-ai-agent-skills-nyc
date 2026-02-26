# AI Task Manager Demo - Sentry Agent Skills Showcase

## Overview
A full-stack task manager with AI features to demonstrate all Sentry agent skills.

## Tech Stack
| Layer | Technology |
|-------|------------|
| Frontend | React 19 + Vite + TypeScript |
| Backend | FastAPI (Python) |
| AI | OpenAI GPT-4o-mini |
| Database | SQLite |

## Project Structure
```
vercel-ai-agent-skills-nyc/
├── frontend/                    # React + Vite
│   ├── src/
│   │   ├── components/          # TaskList, TaskForm, TaskCard, AIAssistant
│   │   ├── services/api.ts      # API client with tracing
│   │   ├── main.tsx             # Sentry init
│   │   └── App.tsx
│   └── package.json
├── backend/                     # FastAPI
│   ├── app/
│   │   ├── main.py              # FastAPI app + Sentry init
│   │   ├── models.py            # SQLAlchemy Task model
│   │   ├── routers/tasks.py     # CRUD endpoints
│   │   ├── routers/ai.py        # AI endpoints
│   │   ├── services/task_service.py
│   │   └── services/ai_service.py
│   └── requirements.txt
├── agents.toml                  # dotagents config
└── README.md
```

## Implementation Phases

### Phase 1: Project Setup
1. Initialize frontend with `npm create vite@latest frontend -- --template react-ts`
2. Initialize backend with FastAPI + SQLite
3. Create `.env` files with your Sentry DSN and OpenAI key
4. *(You'll handle dotagents setup yourself)*

### Phase 2: Sentry Integration (Skills Demo)
Use each skill in order:

| Step | Skill | Action |
|------|-------|--------|
| 1 | `sentry-react-setup` | "Add Sentry to my React app" |
| 2 | `sentry-python-setup` | "Set up Sentry in my FastAPI backend" |
| 3 | `sentry-setup-tracing` | "Enable distributed tracing" |
| 4 | `sentry-setup-logging` | "Add structured logging with Sentry" |
| 5 | `sentry-setup-ai-monitoring` | "Monitor my OpenAI calls" |
| 6 | `sentry-setup-metrics` | "Track custom metrics" |

### Phase 3: Core Features
- **Task CRUD**: Create, read, update, delete tasks
- **AI Categorization**: Auto-categorize tasks via OpenAI
- **AI Suggestions**: Generate task suggestions based on existing tasks

### Phase 4: Intentional Bugs (for `sentry-fix-issues` demo)
| Location | Bug | Trigger |
|----------|-----|---------|
| `task_service.py:get_task_by_id` | NoneType AttributeError | Request non-existent task |
| `ai_service.py:analyze_productivity` | ZeroDivisionError | Call with empty task list |
| `TaskList.tsx:handleTaskClick` | TypeError | Click task with null category |

### Phase 5: Demo Flow
1. Show empty project
2. Use skills to set up Sentry in both frontend and backend
3. Add AI monitoring for OpenAI
4. Configure tracing, logging, metrics
5. Run the app, create tasks, trigger errors
6. Go to Sentry dashboard, show the captured errors
7. Use `sentry-fix-issues` to fix one of the bugs

## Critical Files
- `frontend/src/main.tsx` - React Sentry init
- `backend/app/main.py` - FastAPI Sentry init with all integrations
- `backend/app/services/ai_service.py` - OpenAI integration + intentional bug
- `backend/app/services/task_service.py` - Task logic + tracing + intentional bug

## Environment Variables Needed
```
# Frontend (.env)
VITE_SENTRY_DSN=<your-frontend-dsn>
VITE_API_URL=http://localhost:8000

# Backend (.env)
SENTRY_DSN=<your-backend-dsn>
OPENAI_API_KEY=<your-openai-key>
```

## Verification
1. **Frontend builds**: `cd frontend && npm run build`
2. **Backend runs**: `cd backend && uvicorn app.main:app --reload`
3. **Tasks work**: Create/edit/delete tasks via UI
4. **AI works**: Task categorization returns a category
5. **Sentry receives events**: Check Sentry dashboard for errors and traces
6. **Metrics visible**: Check Sentry Metrics page
7. **Fix issues flow**: Trigger bug → find in Sentry → use `sentry-fix-issues` skill
