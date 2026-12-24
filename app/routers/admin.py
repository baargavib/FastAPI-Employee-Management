
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import UserModel
from app.auth import require_permission

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)


# GET - View all users
@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(
        require_permission("user.view")
    )
):
    users = db.query(UserModel).all()

    return [
        {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_active": user.is_active,
            "employee_id": user.employee_id
        }
        for user in users
    ]
