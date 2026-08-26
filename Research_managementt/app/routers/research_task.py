from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc

from app.db.database import get_db
from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.models.research_task import ResearchTask
from app.schemas.task import (
    TaskCreate, 
    TaskUpdate, 
    TaskResponse, 
    TaskListResponse,
    TaskStatus,
    TaskPriority
)
from app.dependencies.auth import get_current_user

router = APIRouter(tags=["Research Tasks"])

def verify_project_member(project_id: int, user_id: int, db: Session):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")
    
    member = db.query(ResearchMember).filter(ResearchMember.project_id == project_id, ResearchMember.user_id == user_id).first()
    if not member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bạn không phải thành viên của đề tài")
    return project

def verify_assignee_in_project(project_id: int, assignee_id: int, db: Session):
    member = db.query(ResearchMember).filter(ResearchMember.project_id == project_id, ResearchMember.user_id == assignee_id).first()
    if not member:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Người được giao việc không phải thành viên của đề tài")

@router.post("/research-projects/{project_id}/research-tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
def create_task(project_id: int, data: TaskCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    verify_project_member(project_id, current_user.id, db)

    if data.assignee_id:
        verify_assignee_in_project(project_id, data.assignee_id, db)
    
    task = ResearchTask(
        project_id=project_id,
        **data.model_dump()
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task

@router.get("/research-projects/{project_id}/research-tasks", response_model=TaskListResponse)
def get_tasks(
    project_id: int,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    assignee_id: Optional[int] = None,
    search: Optional[str] = None,
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    sort_by: str = Query("created_at", pattern="^(created_at|due_date)$"),
    order: str = Query("desc", pattern="^(asc|desc)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    verify_project_member(project_id, current_user.id, db)

    query = db.query(ResearchTask).filter(ResearchTask.project_id == project_id)

    if status:
        query = query.filter(ResearchTask.status == status)
    if priority:
        query = query.filter(ResearchTask.priority == priority)
    if assignee_id:
        query = query.filter(ResearchTask.assignee_id == assignee_id)
    if search:
        query = query.filter(ResearchTask.title.ilike(f"%{search}%"))

    sort_column = getattr(ResearchTask, sort_by)
    if order == "desc":
        query = query.order_by(desc(sort_column))
    else:
        query = query.order_by(asc(sort_column))

    total = query.count()
    offset = (page - 1) * size
    items = query.offset(offset).limit(size).all()

    return {
        "total": total,
        "page": page,
        "size": size,
        "items": items
    }

@router.get("/research-tasks/{task_id}", response_model=TaskResponse)
def get_task_detail(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(ResearchTask).filter(ResearchTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy nhiệm vụ")
    
    verify_project_member(task.project_id, current_user.id, db)
    return task

@router.patch("/research-tasks/{task_id}", response_model=TaskResponse)
def update_task(task_id: int, data: TaskUpdate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(ResearchTask).filter(ResearchTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy nhiệm vụ")

    verify_project_member(task.project_id, current_user.id, db)

    update_data = data.model_dump(exclude_unset=True)

    if "assignee_id" in update_data and update_data["assignee_id"] is not None:
        verify_assignee_in_project(task.project_id, update_data["assignee_id"], db)

    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)
    return task

@router.delete("/research-tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    task = db.query(ResearchTask).filter(ResearchTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy nhiệm vụ")

    verify_project_member(task.project_id, current_user.id, db)

    db.delete(task)
    db.commit()
    return None