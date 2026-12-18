from pydantic import BaseModel, Field


class EmployeeCreate(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    department: str = Field(min_length=2, max_length=100)
    salary: float = Field(gt=0)


class EmployeeResponse(BaseModel):
    id: int
    name: str
    department: str
    salary: float

    class Config:
        from_attributes = True