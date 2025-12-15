from fastapi import APIRouter, Depends, HTTPException, status
import services.auth_service as auth_service
import services.user_service as user_service
from database import execute_query

router = APIRouter(prefix="/admin", tags=["Administration"])

@router.get("/dashboard")
def admin_dashboard(current_user: dict = Depends(auth_service.AuthService.get_current_user)):
    """
    Admin dashboard with statistics
    """
    if not current_user['is_admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required"
        )
    
    # Get statistics
    stats = execute_query(
        """
        SELECT 
            (SELECT COUNT(*) FROM users) as total_users,
            (SELECT COUNT(*) FROM posts) as total_posts,
            (SELECT COUNT(*) FROM comments) as total_comments,
            (SELECT COUNT(*) FROM reports WHERE status = 'pending') as pending_reports,
            (SELECT COUNT(*) FROM users WHERE created_at >= DATE_SUB(NOW(), INTERVAL 7 DAY)) as new_users_week
        """,
        fetch_one=True
    )
    
    return stats

@router.post("/users/{user_id}/toggle-active")
def toggle_user_active(
    user_id: int,
    current_user: dict = Depends(auth_service.AuthService.get_current_user)
):
    """
    Toggle user active status (admin only)
    """
    if not current_user['is_admin']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required"
        )
    
    user = user_service.UserService.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    # Toggle active status
    new_status = not user['is_active']
    execute_query(
        "UPDATE users SET is_active = %s WHERE id = %s",
        (new_status, user_id)
    )
    
    return {
        "message": f"User {'activated' if new_status else 'deactivated'}",
        "user_id": user_id,
        "is_active": new_status
    }