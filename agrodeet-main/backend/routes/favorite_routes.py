from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import services.favorite_service as favorite_service
import services.auth_service as auth_service
import services.post_service as post_service

router = APIRouter(prefix="/favorites", tags=["Favorites"])

@router.post("/{post_id}")
def add_favorite(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Add a post to favorites
    """
    return favorite_service.FavoriteService.add_favorite(current_user['id'], post_id)

@router.delete("/{post_id}")
def remove_favorite(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Remove a post from favorites
    """
    return favorite_service.FavoriteService.remove_favorite(current_user['id'], post_id)

@router.get("/")
def get_user_favorites(
    skip: int = 0,
    limit: int = 100,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Get user's favorite posts
    """
    posts = favorite_service.FavoriteService.get_user_favorites(current_user['id'], skip, limit)
    return posts

@router.get("/{post_id}/check")
def check_favorite(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Check if a post is favorited
    """
    is_favorited = favorite_service.FavoriteService.is_favorited(current_user['id'], post_id)
    return {"is_favorited": is_favorited}