from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EmployeeModel
from app.schemas import EmployeeV2Response
from app.auth import require_permission

router = APIRouter(
    prefix="/employees",
    tags=["Employees V2"]
)


@router.get("/", response_model=list[EmployeeV2Response])
def get_employees_v2(
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.view"))
):
    employees = db.query(EmployeeModel).all()

    return [
        {
            "employee_details": {
                "id": employee.id,
                "name": employee.name
            },
            "job_information": {
                "department": employee.department,
                "salary": float(employee.salary)
            }
        }
        for employee in employees
    ]