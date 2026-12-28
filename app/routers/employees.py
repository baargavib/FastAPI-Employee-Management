import math

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models import EmployeeModel
from app.schemas import (
    EmployeeCreate,
    EmployeeResponse,
    EmployeePaginatedResponse
)
from app.auth import require_permission
from slowapi import Limiter
from slowapi.util import get_remote_address
from fastapi import Request
from app.limiter import limiter
from app.redis_client import redis_client
import json
from sqlalchemy.exc import IntegrityError

limiter = Limiter(key_func=get_remote_address)

router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)
def clear_employee_cache():
    keys = redis_client.keys("employees:*")

    if keys:
        redis_client.delete(*keys)

# ==================================
# GET - All Employees
# Filtering + Sorting + Pagination
# ==================================

@router.get("/", response_model=EmployeePaginatedResponse)
@limiter.limit("10/minute")
def get_employees(
    request: Request,
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    department: str | None = None,
    sort_by: str = Query("id"),
    order: str = Query("asc"),
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.view"))
):
    skip = (page - 1) * limit
    cache_key = f"employees:{page}:{limit}:{department}:{sort_by}:{order}"

    cached_data = redis_client.get(cache_key)

    if cached_data:
        return json.loads(cached_data)

    # Start query
    query = db.query(EmployeeModel)

    # Filtering
    if department:
        query = query.filter(
            EmployeeModel.department == department
        )

    # Allowed sorting columns
    allowed_sort_columns = {
        "id": EmployeeModel.id,
        "name": EmployeeModel.name,
        "salary": EmployeeModel.salary,
        "department": EmployeeModel.department
    }

    # Validate sorting column
    if sort_by not in allowed_sort_columns:
        raise HTTPException(
            status_code=400,
            detail="Invalid sorting column"
        )

    # Validate sorting order
    if order not in ["asc", "desc"]:
        raise HTTPException(
            status_code=400,
            detail="Order must be asc or desc"
        )

    # Apply sorting
    sort_column = allowed_sort_columns[sort_by]

    if order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # Count filtered employees
    total_records = query.count()

    # Calculate total pages
    total_pages = math.ceil(total_records / limit)

    # Apply pagination
    employees = (
        query
        .offset(skip)
        .limit(limit)
        .all()
    )

    response_data = {
        "total_records": total_records,
        "total_pages": total_pages,
        "current_page": page,
        "page_size": limit,
        "employees": employees
    }

    redis_client.setex(
        cache_key,
        60,
        json.dumps(
            EmployeePaginatedResponse.model_validate(
                response_data
            ).model_dump(mode="json")
        )
    )

    return response_data


# ==================================
# GET - Salary Analysis
# ==================================

@router.get("/salary-analysis")
def salary_analysis(
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("salary.view"))
):
    total_employees = db.query(
        func.count(EmployeeModel.id)
    ).scalar()

    total_salary = db.query(
        func.sum(EmployeeModel.salary)
    ).scalar()

    average_salary = db.query(
        func.avg(EmployeeModel.salary)
    ).scalar()

    highest_salary = db.query(
        func.max(EmployeeModel.salary)
    ).scalar()

    lowest_salary = db.query(
        func.min(EmployeeModel.salary)
    ).scalar()

    return {
        "total_employees": total_employees,
        "total_salary": total_salary,
        "average_salary": average_salary,
        "highest_salary": highest_salary,
        "lowest_salary": lowest_salary
    }


# ==================================
# GET - Employees by Department
# ==================================

@router.get(
    "/department/{department_name}",
    response_model=list[EmployeeResponse]
)
def get_employees_by_department(
    department_name: str,
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.view"))
):
    employees = db.query(EmployeeModel).filter(
        EmployeeModel.department == department_name
    ).all()

    if not employees:
        raise HTTPException(
            status_code=404,
            detail="No employees found in this department"
        )

    return employees


# ==================================
# GET - Employee by ID
# ==================================

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.view"))
):
    employee = db.query(EmployeeModel).filter(
        EmployeeModel.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


# ==================================
# POST - Add Employee
# ==================================

@router.post("/", response_model=EmployeeResponse)
def add_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.create"))
):
    try:
        new_employee = EmployeeModel(**employee.model_dump())
        print("Pydantic data:", employee.model_dump())
        print("SQLAlchemy DepartmentID:", new_employee.DepartmentID)

        db.add(new_employee)
        db.commit()
        db.refresh(new_employee)

        clear_employee_cache()

        return new_employee

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Employee already exists or violates a database constraint"
        )

    except Exception:
        db.rollback()
        raise


# ==================================
# PUT - Update Employee
# ==================================

@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.update"))
):
    existing_employee = db.query(EmployeeModel).filter(
        EmployeeModel.id == employee_id
    ).first()

    if existing_employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    existing_employee.name = employee.name
    existing_employee.department = employee.department
    existing_employee.salary = employee.salary

    db.commit()
    clear_employee_cache()
    db.refresh(existing_employee)

    return existing_employee


# ==================================
# DELETE - Remove Employee
# ==================================

@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(require_permission("employee.delete"))
):
    employee = db.query(EmployeeModel).filter(
        EmployeeModel.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    db.delete(employee)
    db.commit()
    clear_employee_cache()

    return {
        "message": "Employee deleted successfully"
    }
