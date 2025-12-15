from fastapi import HTTPException, status
from schemas.user_schemas import UserUpdate
from database import execute_query

class UserService:
    
    @staticmethod
    def get_all_users(skip: int = 0, limit: int = 100):
        users = execute_query(
            """
            SELECT id, username, email, full_name, bio, profile_picture, 
                   is_active, is_admin, created_at
            FROM users
            LIMIT %s OFFSET %s
            """,
            (limit, skip),
            fetch_all=True
        )
        return users
    
    @staticmethod
    def get_user_by_id(user_id: int):
        user = execute_query(
            """
            SELECT id, username, email, full_name, bio, profile_picture, 
                   is_active, is_admin, created_at
            FROM users
            WHERE id = %s
            """,
            (user_id,),
            fetch_one=True
        )
        return user
    
    @staticmethod
    def get_user_by_username(username: str):
        user = execute_query(
            """
            SELECT id, username, email, full_name, bio, profile_picture, 
                   is_active, is_admin, created_at
            FROM users
            WHERE username = %s
            """,
            (username,),
            fetch_one=True
        )
        return user
    
    @staticmethod
    def update_user(user_id: int, user_data: UserUpdate):
        # Build update query
        update_fields = []
        params = []
        
        if user_data.username is not None:
            update_fields.append("username = %s")
            params.append(user_data.username)
        
        if user_data.email is not None:
            update_fields.append("email = %s")
            params.append(user_data.email)
        
        if user_data.full_name is not None:
            update_fields.append("full_name = %s")
            params.append(user_data.full_name)
        
        if user_data.bio is not None:
            update_fields.append("bio = %s")
            params.append(user_data.bio)
        
        if user_data.profile_picture is not None:
            update_fields.append("profile_picture = %s")
            params.append(user_data.profile_picture)
        
        if not update_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No fields to update"
            )
        
        params.append(user_id)
        
        execute_query(
            f"""
            UPDATE users 
            SET {', '.join(update_fields)}
            WHERE id = %s
            """,
            params
        )
        
        return UserService.get_user_by_id(user_id)
    
    @staticmethod
    def delete_user(user_id: int):
        # Soft delete (mark as inactive)
        execute_query(
            "UPDATE users SET is_active = FALSE WHERE id = %s",
            (user_id,)
        )
        return {"message": "User deactivated successfully"}
    
    @staticmethod
    def get_user_profile(user_id: int):
        user = UserService.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Get counts
        counts = execute_query(
            """
            SELECT 
                (SELECT COUNT(*) FROM posts WHERE user_id = %s) as total_posts,
                (SELECT COUNT(*) FROM comments WHERE user_id = %s) as total_comments,
                (SELECT COUNT(*) FROM favorites WHERE user_id = %s) as total_favorites,
                (SELECT COUNT(*) FROM follows WHERE following_id = %s) as total_followers,
                (SELECT COUNT(*) FROM follows WHERE follower_id = %s) as total_following
            """,
            (user_id, user_id, user_id, user_id, user_id),
            fetch_one=True
        )
        
        return {
            **user,
            **counts
        }