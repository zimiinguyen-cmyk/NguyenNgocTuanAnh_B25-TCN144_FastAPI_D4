from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.user import User
from app.dependencies.auth import get_current_user, get_current_admin

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/me")
def get_my_profile(current_user: User = Depends(get_current_user)):
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_active": current_user.is_active
    }

@router.get("")
def get_users(search: str = None, is_active: bool = None, db: Session = Depends(get_db), current_admin: User = Depends(get_current_admin)):
    query = db.query(User)
    if search:
        query = query.filter((User.full_name.like(f"%{search}%")) | (User.email.like(f"%{search}%")))

    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    users = query.all()

    result = []

    for user in users:
        result.append({
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "role": user.role,
            "is_active": user.is_active
        })
    return result