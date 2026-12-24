
from app.database import SessionLocal
from app.models import RoleModel, PermissionModel

# Permissions to create
permissions_data = {
    "employee.view": "View employee information",
    "employee.create": "Create new employees",
    "employee.update": "Update employee information",
    "employee.delete": "Delete employees",
    "salary.view": "View salary analysis",
    "user.view": "View all users"
}

# Roles and their permissions
roles_data = {
    "Admin": [
        "employee.view",
        "employee.create",
        "employee.update",
        "employee.delete",
        "salary.view",
        "user.view"
    ],

    "HR Manager": [
        "employee.view",
        "employee.create",
        "employee.update",
        "salary.view"
    ],

    "Employee": [
        "employee.view"
    ]
}


def seed_rbac():

    db = SessionLocal()

    try:
        # STEP 1: Create permissions
        permission_objects = {}

        for name, description in permissions_data.items():

            permission = db.query(PermissionModel).filter(
                PermissionModel.name == name
            ).first()

            if permission is None:
                permission = PermissionModel(
                    name=name,
                    description=description
                )
                db.add(permission)

            permission_objects[name] = permission

        db.flush()

        # STEP 2: Create roles and assign permissions
        for role_name, permission_names in roles_data.items():

            role = db.query(RoleModel).filter(
                RoleModel.name == role_name
            ).first()

            if role is None:
                role = RoleModel(
                    name=role_name,
                    description=f"{role_name} role"
                )
                db.add(role)

            for permission_name in permission_names:

                permission = permission_objects[permission_name]

                if permission not in role.permissions:
                    role.permissions.append(permission)

        # STEP 3: Save everything
        db.commit()

        print("RBAC roles and permissions created successfully!")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_rbac()
