
from pydantic import BaseModel, Field, ConfigDict


# ==============================
# EMPLOYEE SCHEMAS
# ==============================
class EmployeeCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    department: str = Field(min_length=2, max_length=100)
    salary: float = Field(gt=0)
    DepartmentID: int

class EmployeeResponse(BaseModel):
    id: int
    name: str
    department: str
    salary: float

    model_config = ConfigDict(from_attributes=True)


# ==============================
# DEPARTMENT SCHEMAS
# ==============================

class DepartmentCreate(BaseModel):
    DepartmentID: int
    DepartmentName: str = Field(min_length=2, max_length=100)


class DepartmentResponse(BaseModel):
    DepartmentID: int
    DepartmentName: str
    Location: str | None = None

    model_config = ConfigDict(from_attributes=True)


# ==============================
# USER REGISTRATION SCHEMA
# ==============================

class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    password: str = Field(min_length=8, max_length=128)


# ==============================
# USER RESPONSE SCHEMA
# ==============================

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


# ==============================
# USER LOGIN SCHEMA
# ==============================

class UserLogin(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=8, max_length=128)


# ==============================
# JWT TOKEN RESPONSE SCHEMA
# ==============================

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# ==============================
# EMPLOYEE PAGINATED RESPONSE SCHEMA
# ==============================
class EmployeePaginatedResponse(BaseModel):
    total_records: int
    total_pages: int
    current_page: int
    page_size: int
    employees: list[EmployeeResponse]

# ==============================
# EMPLOYEE V2 RESPONSE SCHEMA
# ==============================

class EmployeeV2Response(BaseModel):
    employee_details: dict
    job_information: dict