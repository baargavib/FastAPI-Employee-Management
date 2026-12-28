from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    Table,
    DateTime,
    Numeric,
    func
)

from sqlalchemy.orm import relationship

# Import the SAME Base from database.py
from app.database import Base
# Employee table definition
class EmployeeModel(Base):

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    department = Column(String(100), nullable=False)
    salary = Column(Numeric(10, 2), nullable=False)

    DepartmentID = Column(
        Integer,
        ForeignKey("Departments.DepartmentID"),
        nullable=False
    )

    department_info = relationship("DepartmentModel")

    user = relationship(
        "UserModel",
        back_populates="employee",
        uselist=False
    )
user_roles = Table(
    "user_roles",
    Base.metadata,

    Column(
        "user_id",
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True
    )
)
role_permissions = Table(
    "role_permissions",
    Base.metadata,

    Column(
        "role_id",
        Integer,
        ForeignKey("roles.id", ondelete="CASCADE"),
        primary_key=True
    ),

    Column(
        "permission_id",
        Integer,
        ForeignKey("permissions.id", ondelete="CASCADE"),
        primary_key=True
    )
)
#Department table definition
class DepartmentModel(Base):

    __tablename__ = "Departments"

    DepartmentID = Column(Integer, primary_key=True, index=True)
    DepartmentName = Column(String(100), nullable=False, unique=True)
    Location = Column(String(100), nullable=True)

# user table definition
class UserModel(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    roles = relationship(
        "RoleModel",
        secondary=user_roles,
        back_populates="users"
    )

    employee_id = Column(
        Integer,
        ForeignKey("employees.id"),
        nullable=True,
        unique=True
    )
    employee = relationship(
        "EmployeeModel",
        back_populates="user",
        uselist=False
    )

# Role table definition
class RoleModel(Base):
    __tablename__ = "roles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(200))

    users = relationship(
        "UserModel",
        secondary=user_roles,
        back_populates="roles"
    )
    permissions = relationship(
        "PermissionModel",
        secondary=role_permissions,
        back_populates="roles"
    )

#Permission table definition

class PermissionModel(Base):
    __tablename__ = "permissions"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(100), unique=True, nullable=False)

    description = Column(String(200))

    roles = relationship(
        "RoleModel",
        secondary=role_permissions,
        back_populates="permissions"
    )