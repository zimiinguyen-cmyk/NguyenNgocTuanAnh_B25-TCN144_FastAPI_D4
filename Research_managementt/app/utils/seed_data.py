from datetime import datetime, timedelta
from app.db.database import SessionLocal, engine, Base
from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_member import ResearchMember
from app.models.research_task import ResearchTask
from app.core.security import hash_password

def seed_data():
    db = SessionLocal()
    try:
        if db.query(User).first():
            print("Database đã có dữ liệu, bỏ qua thao tác seed.")
            return

        print("Đang khởi tạo dữ liệu mẫu...")

        admin = User(
            email="admin@ptit.edu.vn",
            password_hash=hash_password("admin123"),
            full_name="Quản Trị Viên",
            role="ADMIN",
            is_active=True,
            created_at=datetime.now()
        )
        user_tu = User(
            email="tu@ptit.edu.vn",
            password_hash=hash_password("123456"),
            full_name="Tăng Thanh Tú",
            role="USER",
            is_active=True,
            created_at=datetime.now()
        )
        user_linh = User(
            email="linh@ptit.edu.vn",
            password_hash=hash_password("123456"),
            full_name="Nguyễn Mai Linh",
            role="USER",
            is_active=True,
            created_at=datetime.now()
        )

        db.add_all([admin, user_tu, user_linh])
        db.commit()

        db.refresh(user_tu)
        db.refresh(user_linh)

        proj_ai = ResearchProject(
            name="Ứng dụng LLM trong Y tế",
            description="Nghiên cứu mô hình ngôn ngữ lớn hỗ trợ tra cứu bệnh án điện tử",
            owner_id=user_tu.id,
            created_at=datetime.now()
        )
        proj_iot = ResearchProject(
            name="Hệ thống IoT Giám sát Nhà màng",
            description="Mạng cảm biến nhiệt độ, độ ẩm truyền dữ liệu MQTT",
            owner_id=user_linh.id,
            created_at=datetime.now()
        )

        db.add_all([proj_ai, proj_iot])
        db.commit()

        db.refresh(proj_ai)
        db.refresh(proj_iot)

        members = [
            ResearchMember(project_id=proj_ai.id, user_id=user_tu.id, role="OWNER", joined_at=datetime.now()),
            ResearchMember(project_id=proj_ai.id, user_id=user_linh.id, role="MEMBER", joined_at=datetime.now()),
            ResearchMember(project_id=proj_iot.id, user_id=user_linh.id, role="OWNER", joined_at=datetime.now()),
        ]
        db.add_all(members)
        db.commit()

        now = datetime.now()
        tasks = [
            ResearchTask(
                project_id=proj_ai.id,
                title="Thu thập và gán nhãn tập dữ liệu",
                description="Tổng hợp tối thiểu 1000 mẫu hội thoại y khoa",
                assignee_id=user_linh.id,
                status="IN_PROGRESS",
                priority="HIGH",
                due_date=now + timedelta(days=7),
                created_at=now
            ),
            ResearchTask(
                project_id=proj_ai.id,
                title="Huấn luyện mô hình cơ sở",
                description="Fine-tuning mô hình trên máy chủ GPU",
                assignee_id=user_tu.id,
                status="TODO",
                priority="HIGH",
                due_date=now + timedelta(days=14),
                created_at=now
            ),
            ResearchTask(
                project_id=proj_ai.id,
                title="Viết tài liệu tổng kết kỹ thuật",
                description="Soạn thảo báo cáo kết quả đánh giá thực nghiệm",
                assignee_id=None,
                status="TODO",
                priority="MEDIUM",
                due_date=now + timedelta(days=20),
                created_at=now
            ),
            ResearchTask(
                project_id=proj_iot.id,
                title="Lập trình firmware chip ESP32",
                description="Kết nối cảm biến DHT22 và gửi tín hiệu định kỳ",
                assignee_id=user_linh.id,
                status="DONE",
                priority="MEDIUM",
                due_date=now - timedelta(days=1),
                created_at=now - timedelta(days=5)
            )
        ]
        db.add_all(tasks)
        db.commit()

        print("Đã seed dữ liệu mẫu thành công!")

    except Exception as e:
        db.rollback()
        print(f"Lỗi khi seed dữ liệu: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    seed_data()