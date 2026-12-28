from fastapi import FastAPI
from pydantic import BaseModel
from app.routers import employees
from app.routers.users import router as users_router
from app.routers import admin
from app.routers import employees_v2
from pydantic import BaseModel, Field, ConfigDict
from fastapi.middleware.cors import CORSMiddleware
from app.limiter import limiter
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded



app = FastAPI(
    title="Employee Management API",
    description="REST API built using FastAPI and SQL Server",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)
app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler
)
app.include_router(users_router)
# Register the employee router
# Existing endpoint (hidden from Swagger)
app.include_router(
    employees.router,
    include_in_schema=False
)

# Version 1 endpoint (visible in Swagger)
app.include_router(
    employees.router,
    prefix="/api/v1"
)
# Version 2 employee API
app.include_router(
    employees_v2.router,
    prefix="/api/v2"
)
app.include_router(admin.router)

@app.get("/")
def home():
    return {
        "message": "Employee Management API is running!"
    }
class EmployeeV2Response(BaseModel):
    employee_details: dict
    job_information: dict
