from fastapi import FastAPI
from app.routers import employees
from app.routers.users import router as users_router
from app.routers import admin
from fastapi.middleware.cors import CORSMiddleware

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
app.include_router(users_router)
# Register the employee router
app.include_router(employees.router)
app.include_router(admin.router)

@app.get("/")
def home():
    return {
        "message": "Employee Management API is running!"
    }