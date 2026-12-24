
import csv
import secrets

from app.database import SessionLocal
from app.models import EmployeeModel, UserModel, RoleModel
from app.security import hash_password


def generate_employee_users():

    db = SessionLocal()
    credentials = []

    try:
        # Find the default Employee role
        employee_role = db.query(RoleModel).filter(
            RoleModel.name == "Employee"
        ).first()
        if employee_role is None:
            raise Exception("Employee role not found. Run seed_rbac.py first.")

        # Get the first 10 employees
        employees = db.query(EmployeeModel).order_by(
            EmployeeModel.id
        ).limit(10).all()

        # Get all existing employees
        employees = db.query(EmployeeModel).order_by(
            EmployeeModel.id
        ).all()

        created_count = 0
        skipped_count = 0

        for employee in employees:

            # Skip employees who already have a linked account
            if employee.user is not None:
                skipped_count += 1
                continue

            username = f"employee_{employee.id}"
            email = f"employee_{employee.id}@example.com"

            # Check for username/email conflicts
            existing_user = db.query(UserModel).filter(
                (UserModel.username == username) |
                (UserModel.email == email)
            ).first()

            if existing_user is not None:
                print(f"Skipped employee ID {employee.id}: account conflict")
                skipped_count += 1
                continue

            # Generate a random initial password
            temporary_password = secrets.token_urlsafe(12)

            new_user = UserModel(
                username=username,
                email=email,
                password_hash=hash_password(temporary_password),
                employee_id=employee.id,
                is_active=True
            )

            # Assign default Employee role
            new_user.roles.append(employee_role)

            db.add(new_user)

            credentials.append({
                "employee_id": employee.id,
                "employee_name": employee.name,
                "username": username,
                "email": email,
                "temporary_password": temporary_password
            })

            created_count += 1

        # Save credentials before committing so passwords aren't lost
        with open(
            "generated_employee_credentials.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=[
                    "employee_id",
                    "employee_name",
                    "username",
                    "email",
                    "temporary_password"
                ]
            )

            writer.writeheader()
            writer.writerows(credentials)

        db.commit()

        print("Employee account generation completed!")
        print("Accounts created:", created_count)
        print("Accounts skipped:", skipped_count)
        print("Credentials saved in generated_employee_credentials.csv")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    generate_employee_users()
