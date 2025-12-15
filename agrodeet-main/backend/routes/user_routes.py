from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from schemas.user_schemas import UserResponse, UserUpdate
import services.user_service as user_service
import services.auth_service as auth_service

router = APIRouter(prefix="/users", tags=["Users"])

@router.get("/", response_model=List[UserResponse])
def get_all_users(skip: int = 0, limit: int = 100):
    """
    Get all users
    """
    return user_service.UserService.get_all_users(skip, limit)

@router.get("/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """
    Get user by ID
    """
    user = user_service.UserService.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Update user information
    """
    # Check if user is updating their own profile or is admin
    if current_user['id'] != user_id and not current_user['is_admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this user"
        )
    
    return user_service.UserService.update_user(user_id, user_data)

@router.delete("/{user_id}")
def delete_user(
    user_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Delete user (admin only)
    """
    if not current_user['is_admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only administrators can delete users"
        )
    
    return user_service.UserService.delete_user(user_id)

@router.get("/{user_id}/profile")
def get_user_profile(user_id: int):
    """
    Get user profile with statistics
    """
    return user_service.UserService.get_user_profile(user_id)

@router.get("/username/{username}", response_model=UserResponse)
def get_user_by_username(username: str):
    """
    Get user by username
    """
    user = user_service.UserService.get_user_by_username(username)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user