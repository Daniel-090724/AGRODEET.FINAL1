from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional
from schemas.post_schemas import PostCreate, PostUpdate, PostResponse
import services.post_service as post_service
import services.auth_service as auth_service

router = APIRouter(prefix="/posts", tags=["Posts"])

@router.post("/", response_model=PostResponse)
def create_post(
    post_data: PostCreate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Create a new post
    """
    return post_service.PostService.create_post(current_user['id'], post_data)

@router.get("/", response_model=List[PostResponse])
def get_all_posts(
    skip: int = 0,
    limit: int = 100,
    category: Optional[str] = Query(None),
    user_id: Optional[int] = Query(None),
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Get all posts with optional filtering
    """
    return post_service.PostService.get_all_posts(
        skip, limit, category, user_id, current_user['id']
    )

@router.get("/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Get post by ID
    """
    return post_service.PostService.get_post_by_id(post_id, current_user['id'])

@router.put("/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post_data: PostUpdate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Update a post
    """
    return post_service.PostService.update_post(post_id, current_user['id'], post_data)

@router.delete("/{post_id}")
def delete_post(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Delete a post
    """
    return post_service.PostService.delete_post(post_id, current_user['id'])

@router.post("/{post_id}/like")
def like_post(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Like a post
    """
    post_service.PostService.increment_like_count(post_id)
    return {"message": "Post liked"}

@router.post("/{post_id}/unlike")
def unlike_post(
    post_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Unlike a post
    """
    post_service.PostService.decrement_like_count(post_id)
    return {"message": "Post unliked"}