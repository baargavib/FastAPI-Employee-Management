
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.database import get_db
from app.models import UserModel

from app.schemas import (
    UserCreate,
    UserResponse,
    UserLogin,
    TokenResponse
)

from app.security import hash_password, verify_password
from app.auth import create_access_token
from app.auth import create_access_token, get_current_user


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# =====================================
# USER REGISTRATION
# =====================================

@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
):

    # Check duplicate username or email
    existing_user = db.query(UserModel).filter(
        or_(
            UserModel.username == user.username,
            UserModel.email == user.email
        )
    ).first()

    if existing_user:

        if existing_user.username == user.username:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Username already registered"
            )

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    # Hash the password
    hashed_password = hash_password(user.password)

    # Create new user
    new_user = UserModel(
        username=user.username,
        email=user.email,
        password_hash=hashed_password
    )

    # Save user
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


# =====================================
# USER LOGIN
# =====================================

@router.post(
    "/login",
    response_model=TokenResponse,
    status_code=status.HTTP_200_OK
)
def login_user(
    user: UserLogin,
    db: Session = Depends(get_db)
):

    # Find user using username
    db_user = db.query(UserModel).filter(
        UserModel.username == user.username
    ).first()

    # Verify username and password
    if not db_user or not verify_password(
        user.password,
        db_user.password_hash
    ):

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password"
        )

    # Check whether account is active
    if not db_user.is_active:

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )

    # Generate JWT access token
    access_token = create_access_token(db_user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get(
    "/me",
    response_model=UserResponse
)
def get_my_profile(
    current_user: UserModel = Depends(get_current_user)
):

    return current_user
