
from sqlalchemy import Column, Integer, String, Numeric
from sqlalchemy.orm import declarative_base

# Create a base class for database models
Base = declarative_base()

# Employee table definition
class EmployeeModel(Base):

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    salary = Column(Numeric(10, 2), nullable=False)
