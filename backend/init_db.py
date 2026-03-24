from database import engine, Base, SessionLocal
from models.role import Role, RoleEnum
from models.user import User
from utils.security import get_password_hash
import uuid

def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Create roles if not exist
    roles = {
        "admin": RoleEnum.admin,
        "editor": RoleEnum.editor,
        "uploader": RoleEnum.uploader,
        "viewer": RoleEnum.viewer
    }

    for name, role_enum in roles.items():
        if not db.query(Role).filter(Role.name == role_enum).first():
            role = Role(id=str(uuid.uuid4()), name=role_enum)
            db.add(role)

    db.commit()

    # Create default admin user
    admin_role = db.query(Role).filter(Role.name == RoleEnum.admin).first()
    if not db.query(User).filter(User.username == "admin").first():
        admin = User(
            id=str(uuid.uuid4()),
            username="admin",
            password_hash=get_password_hash("admin123"),
            role_id=admin_role.id
        )
        db.add(admin)

    db.commit()
    db.close()
    print("Database initialized!")

if __name__ == "__main__":
    init_db()
