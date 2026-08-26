from datetime import datetime
from app.db.database import Base
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Enum
from sqlalchemy.orm import relationship

class ResearchMember(Base):
    __tablename__ = "research_members"
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)
    project_id = Column(Integer, ForeignKey("research_projects.id"), primary_key=True)
    role = Column(Enum("OWNER", "MEMBER"), nullable=False)
    joined_at = Column(DateTime, default=datetime.now, nullable=False)
    user = relationship("User", back_populates="memberships")
    project = relationship("ResearchProject", back_populates="members")