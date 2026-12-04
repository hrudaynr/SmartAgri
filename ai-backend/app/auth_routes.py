from datetime import datetime, timedelta, timezone
import os

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from app.database import get_db
from app.auth_models import User
from app.labour_models import Labourer
from app.auth_schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse
)


router = APIRouter(
    prefix="/api/auth",
    tags=["Authentication"]
)


# =====================================
# SECURITY CONFIGURATION
# =====================================

SECRET_KEY = os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError(
        "JWT_SECRET_KEY environment variable is not configured."
    )

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

password_hash = PasswordHash.recommended()

# HTTP Bearer authentication for Swagger
security = HTTPBearer()


# =====================================
# PASSWORD FUNCTIONS
# =====================================

def hash_password(password: str):
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str):
    return password_hash.verify(password, hashed_password)


# =====================================
# JWT FUNCTIONS
# =====================================

def create_access_token(user: User):

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user.id),
        "role": user.role,
        "exp": expire
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


# =====================================
# REGISTER
# =====================================

@router.post("/register", status_code=201)
def register_user(
    data: RegisterRequest,
    db: Session = Depends(get_db)
):

    if data.role not in ["farmer", "worker"]:
        raise HTTPException(
            status_code=400,
            detail="Role must be farmer or worker."
        )

    existing_user = db.query(User).filter(
        User.phone == data.phone
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Phone number already registered."
        )

    new_labourer = None

    try:

        if data.role == "worker":

            required_fields = [
                data.state,
                data.district,
                data.village,
                data.skills
            ]

            if not all(required_fields):
                raise HTTPException(
                    status_code=400,
                    detail="Worker location and skills are required."
                )

            if data.daily_wage is None or data.daily_wage <= 0:
                raise HTTPException(
                    status_code=400,
                    detail="A valid daily wage is required."
                )

            new_labourer = Labourer(
                name=data.name,
                phone=data.phone,
                state=data.state,
                district=data.district,
                village=data.village,
                skills=data.skills,
                experience=data.experience,
                daily_wage=data.daily_wage,
                availability=True
            )

            db.add(new_labourer)
            db.flush()

        new_user = User(
            name=data.name,
            phone=data.phone,
            password_hash=hash_password(data.password),
            role=data.role,
            labourer_id=(
                new_labourer.id if new_labourer else None
            )
        )

        db.add(new_user)
        db.commit()
        db.refresh(new_user)

        return {
            "success": True,
            "message": "Registration successful.",
            "user": {
                "id": new_user.id,
                "name": new_user.name,
                "phone": new_user.phone,
                "role": new_user.role,
                "labourer_id": new_user.labourer_id
            }
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Registration failed."
        )


# =====================================
# LOGIN
# =====================================

@router.post("/login", response_model=TokenResponse)
def login_user(
    data: LoginRequest,
    db: Session = Depends(get_db)
):

    user = db.query(User).filter(
        User.phone == data.phone
    ).first()

    if not user or not verify_password(
        data.password,
        user.password_hash
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid phone number or password."
        )

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.name,
            "phone": user.phone,
            "role": user.role,
            "labourer_id": user.labourer_id
        }
    }


# =====================================
# CURRENT USER
# =====================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):

    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token.",
        headers={"WWW-Authenticate": "Bearer"}
    )

    token = credentials.credentials

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if not user_id:
            raise credentials_error

        user_id = int(user_id)

    except (JWTError, ValueError, TypeError):
        raise credentials_error

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise credentials_error

    return user


# =====================================
# ROLE PROTECTION
# =====================================

def require_role(role: str):

    def role_checker(
        current_user: User = Depends(get_current_user)
    ):

        if current_user.role != role:
            raise HTTPException(
                status_code=403,
                detail="You do not have permission."
            )

        return current_user

    return role_checker


# =====================================
# CURRENT USER PROFILE
# =====================================

@router.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return {
        "id": current_user.id,
        "name": current_user.name,
        "phone": current_user.phone,
        "role": current_user.role,
        "labourer_id": current_user.labourer_id
    }