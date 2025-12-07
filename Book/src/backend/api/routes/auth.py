from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional
import uuid
from datetime import datetime

router = APIRouter()

# Models
class UserRegistration(BaseModel):
    email: str
    password: str
    hardware_experience: Optional[str] = None
    software_experience: Optional[str] = None
    education_background: Optional[str] = None
    role: Optional[str] = None

class UserLogin(BaseModel):
    email: str
    password: str

class UserResponse(BaseModel):
    id: str
    email: str
    hardware_experience: Optional[str] = None
    software_experience: Optional[str] = None
    education_background: Optional[str] = None
    role: Optional[str] = None
    created_at: datetime

# Mock user database - in real implementation this would connect to Neon Postgres
mock_users_db = {}

@router.post("/register", response_model=UserResponse, summary="User registration")
async def register_user(user_data: UserRegistration):
    """
    Register a new user with background information
    """
    try:
        # Check if user already exists
        if user_data.email in mock_users_db:
            raise HTTPException(status_code=400, detail="User already exists")

        # Create new user
        user_id = str(uuid.uuid4())
        new_user = {
            "id": user_id,
            "email": user_data.email,
            "password": user_data.password,  # In real implementation, this would be hashed
            "hardware_experience": user_data.hardware_experience,
            "software_experience": user_data.software_experience,
            "education_background": user_data.education_background,
            "role": user_data.role,
            "created_at": datetime.now()
        }

        mock_users_db[user_data.email] = new_user
        print(f"New user registered: {user_data.email}")

        # Return user data (without password)
        return UserResponse(
            id=new_user["id"],
            email=new_user["email"],
            hardware_experience=new_user["hardware_experience"],
            software_experience=new_user["software_experience"],
            education_background=new_user["education_background"],
            role=new_user["role"],
            created_at=new_user["created_at"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/login", summary="User login")
async def login_user(credentials: UserLogin):
    """
    Authenticate user and return session token
    """
    try:
        # Check if user exists
        if credentials.email not in mock_users_db:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        user = mock_users_db[credentials.email]

        # Check password (in real implementation, this would verify hashed password)
        if user["password"] != credentials.password:
            raise HTTPException(status_code=401, detail="Invalid credentials")

        print(f"User logged in: {credentials.email}")

        return {
            "message": "Login successful",
            "user_id": user["id"],
            "email": user["email"]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/profile/{user_id}", response_model=UserResponse, summary="Get user profile")
async def get_user_profile(user_id: str):
    """
    Get user profile information
    """
    try:
        # Find user by ID
        user = None
        for email, u in mock_users_db.items():
            if u["id"] == user_id:
                user = u
                break

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        return UserResponse(
            id=user["id"],
            email=user["email"],
            hardware_experience=user["hardware_experience"],
            software_experience=user["software_experience"],
            education_background=user["education_background"],
            role=user["role"],
            created_at=user["created_at"]
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))