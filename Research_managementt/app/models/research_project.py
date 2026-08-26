from datetime import datetime
from app.db.database import Base
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.orm import relationship

class ResearchProject(Base):
    __tablename__ = "research_projects"
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    owner_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.now(), nullable=False)
    owner = relationship("User", back_populates="owned_projects")
    members = relationship("ResearchMember", back_populates="project")
    tasks = relationship("ResearchTask", back_populates="project")