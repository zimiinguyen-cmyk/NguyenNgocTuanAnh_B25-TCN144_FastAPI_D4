from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.dependencies.auth import get_current_user
from app.schemas.member import MemberCreate

router = APIRouter(prefix="/research-projects", tags=["Research Members"])

@router.post("/{project_id}/members")
def add_member(project_id: int, data: MemberCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")

    if project.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Chỉ OWNER mới được thêm thành viên")

    user = db.query(User).filter(User.id == data.user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy người dùng")

    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Tài khoản người dùng đã bị khóa")

    old_member = db.query(ResearchMember).filter(ResearchMember.project_id == project_id, ResearchMember.user_id == data.user_id).first()

    if old_member:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Người dùng đã là thành viên của đề tài")

    member = ResearchMember(project_id=project_id, user_id=data.user_id, role=data.role, joined_at=datetime.now())
    db.add(member)
    db.commit()
    db.refresh(member)

    return {
        "message": "Thêm thành viên thành công",
        "project_id": member.project_id,
        "user_id": member.user_id,
        "role": member.role,
        "joined_at": member.joined_at
    }

@router.get("/{project_id}/members")
def get_members(project_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")

    member_current_user = db.query(ResearchMember).filter(ResearchMember.project_id == project_id, ResearchMember.user_id == current_user.id).first()

    if not member_current_user:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Bạn không phải thành viên của đề tài")

    members = db.query(ResearchMember).filter(ResearchMember.project_id == project_id).all()

    return [
        {
            "user_id": m.user_id,
            "email": m.user.email,
            "full_name": m.user.full_name,
            "role": m.role,
            "joined_at": m.joined_at
        }
        for m in members
    ]

@router.delete("/{project_id}/members/{user_id}")
def delete_member(project_id: int, user_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    project = db.query(ResearchProject).filter(ResearchProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy đề tài nghiên cứu")

    if project.owner_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Chỉ OWNER mới được xóa thành viên")

    member = db.query(ResearchMember).filter(ResearchMember.project_id == project_id, ResearchMember.user_id == user_id).first()

    if not member:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Không tìm thấy thành viên trong đề tài")

    if member.role == "OWNER":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Không được xóa OWNER của đề tài")

    db.delete(member)
    db.commit()

    return {"message": "Xóa thành viên thành công"}