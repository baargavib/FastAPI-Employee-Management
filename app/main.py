from fastapi import FastAPI
from app.routers import employees

app = FastAPI(
    title="Employee Management API",
    description="REST API built using FastAPI and SQL Server",
    version="1.0.0"
)

# Register the employee router
app.include_router(employees.router)

@app.get("/")
def home():
    return {
        "message": "Employee Management API is running!"
    }