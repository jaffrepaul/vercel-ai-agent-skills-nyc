import os
from dotenv import load_dotenv

load_dotenv()

import sentry_sdk

sentry_sdk.init(
    dsn=os.environ.get("SENTRY_DSN"),
    send_default_pii=True,
    traces_sample_rate=1.0,
    profile_session_sample_rate=1.0,
    profile_lifecycle="trace",
    enable_logs=True,
)

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import engine, Base
from app.routers import tasks, ai

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI Task Manager",
    description="A task manager with AI-powered categorization and suggestions",
    version="1.0.0",
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tasks.router)
app.include_router(ai.router)


@app.get("/")
def root():
    return {"message": "AI Task Manager API", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "healthy"}
