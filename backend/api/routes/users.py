from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from typing import Optional

from models.user import User, UserProfile
from api.routes.auth import get_current_user

router = APIRouter()

# Request/Response models
class UserProfileUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    emergency_contact: Optional[str] = None
    medical_history: Optional[list] = None
    allergies: Optional[list] = None
    current_medications: Optional[list] = None

class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    role: str
    profile: Optional[UserProfile] = None
    is_active: bool

@router.get("/profile", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_user)):
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        role=current_user.role.value,
        profile=current_user.profile,
        is_active=current_user.is_active
    )

@router.put("/profile", response_model=UserResponse)
async def update_profile(
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user)
):
    if current_user.profile is None:
        current_user.profile = UserProfile(
            first_name="",
            last_name=""
        )
    
    # Update profile fields
    update_data = profile_data.dict(exclude_unset=True)
    for field, value in update_data.items():
        if hasattr(current_user.profile, field):
            setattr(current_user.profile, field, value)
    
    await current_user.save()
    
    return UserResponse(
        id=str(current_user.id),
        email=current_user.email,
        username=current_user.username,
        role=current_user.role.value,
        profile=current_user.profile,
        is_active=current_user.is_active
    )
