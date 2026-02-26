from sqlalchemy import Column, Integer, String, Boolean, DateTime, UniqueConstraint
from datetime import datetime

from app.database import Base


class Task(Base):
    __tablename__ = "tasks"

    # INTENTIONAL: Unique constraint on title for demo purposes
    # This will cause IntegrityError when duplicating tasks
    __table_args__ = (
        UniqueConstraint("title", name="uq_task_title"),
    )

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    category = Column(String, nullable=True)
    completed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
