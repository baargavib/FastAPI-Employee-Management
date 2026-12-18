
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import EmployeeModel
from app.schemas import EmployeeCreate, EmployeeResponse
from sqlalchemy import func

router = APIRouter(
    prefix="/employees",
    tags=["Employees"]
)


# GET - All employees
@router.get("/", response_model=list[EmployeeResponse])
def get_employees(db: Session = Depends(get_db)):

    return db.query(EmployeeModel).all()

@router.get("/salary-analysis")
def salary_analysis(db: Session = Depends(get_db)):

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
# GET - Employee by ID
@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(employee_id: int, db: Session = Depends(get_db)):

    employee = db.query(EmployeeModel).filter(
        EmployeeModel.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee


# POST - Add employee
@router.post("/addEmployee", response_model=EmployeeResponse, status_code=201)
def add_employee(employee: EmployeeCreate, db: Session = Depends(get_db)):

    new_employee = EmployeeModel(**employee.model_dump())

    db.add(new_employee)
    db.commit()
    db.refresh(new_employee)

    return new_employee


# PUT - Update employee
@router.put("/{employee_id}", response_model=EmployeeResponse)
def update_employee(
    employee_id: int,
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):

    existing_employee = db.query(EmployeeModel).filter(
        EmployeeModel.id == employee_id
    ).first()

    if existing_employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    existing_employee.name = employee.name
    existing_employee.department = employee.department
    existing_employee.salary = employee.salary

    db.commit()
    db.refresh(existing_employee)

    return existing_employee


# DELETE - Remove employee
@router.delete("/{employee_id}")
def delete_employee(employee_id: int, db: Session = Depends(get_db)):

    employee = db.query(EmployeeModel).filter(
        EmployeeModel.id == employee_id
    ).first()

    if employee is None:
        raise HTTPException(status_code=404, detail="Employee not found")

    db.delete(employee)
    db.commit()

    return {"message": "Employee deleted successfully"}
