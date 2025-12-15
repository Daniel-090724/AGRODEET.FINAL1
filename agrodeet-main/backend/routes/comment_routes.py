from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from schemas.comment_schemas import CommentCreate, CommentUpdate, CommentResponse
import services.comment_service as comment_service
import services.auth_service as auth_service

router = APIRouter(prefix="/comments", tags=["Comments"])

@router.post("/", response_model=CommentResponse)
def create_comment(
    comment_data: CommentCreate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Create a new comment
    """
    return comment_service.CommentService.create_comment(current_user['id'], comment_data)

@router.get("/post/{post_id}", response_model=List[CommentResponse])
def get_comments_by_post(post_id: int, skip: int = 0, limit: int = 100):
    """
    Get all comments for a post
    """
    return comment_service.CommentService.get_comments_by_post(post_id, skip, limit)

@router.get("/{comment_id}", response_model=CommentResponse)
def get_comment(comment_id: int):
    """
    Get comment by ID
    """
    return comment_service.CommentService.get_comment_by_id(comment_id)

@router.put("/{comment_id}", response_model=CommentResponse)
def update_comment(
    comment_id: int,
    comment_data: CommentUpdate,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Update a comment
    """
    return comment_service.CommentService.update_comment(comment_id, current_user['id'], comment_data)

@router.delete("/{comment_id}")
def delete_comment(
    comment_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Delete a comment
    """
    return comment_service.CommentService.delete_comment(comment_id, current_user['id'])