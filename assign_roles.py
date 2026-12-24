
from app.database import SessionLocal
from app.models import UserModel, RoleModel


def assign_role(username, role_name):

    db = SessionLocal()

    try:
        # Find user
        user = db.query(UserModel).filter(
            UserModel.username == username
        ).first()

        if user is None:
            print(f"User '{username}' not found.")
            return

        # Find role
        role = db.query(RoleModel).filter(
            RoleModel.name == role_name
        ).first()

        if role is None:
            print(f"Role '{role_name}' not found.")
            return

        # Avoid duplicate assignment
        if role in user.roles:
            print(f"{role_name} is already assigned to {username}.")
            return

        # Assign role
        user.roles.append(role)

        db.commit()

        print(f"Role '{role_name}' assigned to '{username}' successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":

    assign_role("kathir", "Admin")
