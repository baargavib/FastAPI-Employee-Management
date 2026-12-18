
from app.database import engine
from app.models import Base, EmployeeModel

# Create all tables defined in models.py
Base.metadata.create_all(bind=engine)

print("Employee table created successfully!")
