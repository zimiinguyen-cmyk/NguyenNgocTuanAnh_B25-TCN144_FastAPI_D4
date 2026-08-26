from fastapi import FastAPI
from app.db.database import engine, Base
from app.schemas.response import StandardResponse
from app.models import research_member, research_project, user, research_task
from app.routers.auth import router as auth_router
from app.routers.user import router as user_router
from app.routers.research_project import router as research_project_router
from app.routers.research_member import router as research_member_router
from app.routers.research_task import router as research_task_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Research Group Management API", description="API quản lý nhóm nghiên cứu, đề tài và nhiệm vụ", version="1.0.0")

app.include_router(auth_router)
app.include_router(user_router)
app.include_router(research_project_router)
app.include_router(research_member_router)
app.include_router(research_task_router)

@app.get("/health", response_model=StandardResponse, tags=["Health"])
def health_check():
    return StandardResponse(statusCode=200, message="Hệ thống hoạt động bình thường", data={"status": "healthy"},)