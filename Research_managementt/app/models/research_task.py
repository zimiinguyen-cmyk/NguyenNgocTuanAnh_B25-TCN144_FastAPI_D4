from datetime import datetime
from app.db.database import Base
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship

class ResearchTask(Base):
    __tablename__ = "research_tasks"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(Enum("TODO", "IN_PROGRESS", "DONE"), default="TODO", nullable=False)
    priority = Column(Enum("LOW", "MEDIUM", "HIGH"), default="MEDIUM", nullable=False)
    due_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.now, nullable=False)
    assignee = relationship("User", back_populates="tasks")
    project = relationship("ResearchProject", back_populates="tasks")