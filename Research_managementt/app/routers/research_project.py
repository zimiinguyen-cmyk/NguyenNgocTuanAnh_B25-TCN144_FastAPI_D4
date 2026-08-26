from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.schemas.project import ProjectCreate, ProjectUpdate, ProjectResponse
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/research-projects", tags=["Research Projects"])

@router.post("", response_model=ProjectResponse)
def create_research_project(data: ProjectCreate,  db: Session = Depends(get_db),  current_user: User = Depends(get_current_user)):
    if not data.name.strip():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tên đề tài không được để trống")

    project = ResearchProject(name=data.name, description=data.description, owner_id=current_user.id)
    db.add(project)
    db.commit()
    db.refresh(project)

    member = ResearchMember(project_id=project.id, user_id=current_user.id, role="OWNER")
    db.add(member)
    db.commit()

    return project

@router.get("", response_model=list[ProjectResponse])
def get_my_research_projects(search: str = None, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    query = db.query(ResearchProject).join(ResearchMember, ResearchProject.id == ResearchMember.project_id).filter(ResearchMember.user_id == current_user.id)

    if search:
        query = query.filter(ResearchProject.name.ilike(f"%{search}%"))

    return query.all()

@router.get("/{project_id}", response_model=ProjectResponse)
def get_research_project(project_id: int,  db: Session = Depends(get_db),  current_user: User = Depends(get_current_user)):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")

    member = db.query(ResearchMember).filter(ResearchMember.project_id == project_id,  ResearchMember.user_id == current_user.id).first()

    if not member:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bạn không phải thành viên của đề tài")

    return project

@router.patch("/{project_id}", response_model=ProjectResponse)
def update_research_project(project_id: int,  data: ProjectUpdate,  db: Session = Depends(get_db),  current_user: User = Depends(get_current_user)):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")

    if project.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Chỉ OWNER mới được cập nhật đề tài")

    if data.name is not None:
        if not data.name.strip():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Tên đề tài không được để trống")
        project.name = data.name

    if data.description is not None:
        project.description = data.description

    db.commit()
    db.refresh(project)
    return project

@router.delete("/{project_id}")
def delete_research_project(project_id: int,  db: Session = Depends(get_db),  current_user: User = Depends(get_current_user)):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")

    if project.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Chỉ OWNER mới được xóa đề tài")

    db.delete(project)
    db.commit()
    return {"message": "Xóa đề tài nghiên cứu thành công"}