from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict


class MemberRole(str, Enum):
    OWNER = "OWNER"
    MEMBER = "MEMBER"

class MemberBase(BaseModel):
    role: MemberRole = MemberRole.MEMBER

class MemberCreate(MemberBase):
    user_id: int

class MemberUpdate(BaseModel):
    role: MemberRole

class MemberResponse(MemberBase):
    project_id: int
    user_id: int
    joined_at: datetime
    model_config = ConfigDict(from_attributes=True)