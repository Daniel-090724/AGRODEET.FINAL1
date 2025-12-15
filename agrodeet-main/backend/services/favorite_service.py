from fastapi import HTTPException, status
from database import execute_query

class FavoriteService:
    
    @staticmethod
    def add_favorite(user_id: int, post_id: int):
        # Check if post exists
        post = execute_query(
            "SELECT id FROM posts WHERE id = %s",
            (post_id,),
            fetch_one=True
        )
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check if already favorited
        existing = execute_query(
            "SELECT id FROM favorites WHERE user_id = %s AND post_id = %s",
            (user_id, post_id),
            fetch_one=True
        )
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Post already in favorites"
            )
        
        # Add to favorites
        execute_query(
            "INSERT INTO favorites (user_id, post_id, created_at) VALUES (%s, %s, NOW())",
            (user_id, post_id)
        )
        
        return {"message": "Added to favorites"}
    
    @staticmethod
    def remove_favorite(user_id: int, post_id: int):
        # Remove from favorites
        result = execute_query(
            "DELETE FROM favorites WHERE user_id = %s AND post_id = %s",
            (user_id, post_id)
        )
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Favorite not found"
            )
        
        return {"message": "Removed from favorites"}
    
    @staticmethod
    def get_user_favorites(user_id: int, skip: int = 0, limit: int = 100):
        favorites = execute_query(
            """
            SELECT p.*, u.username, u.profile_picture as user_profile_picture, 1 as is_favorited
            FROM favorites f
            JOIN posts p ON f.post_id = p.id
            JOIN users u ON p.user_id = u.id
            WHERE f.user_id = %s
            ORDER BY f.created_at DESC
            LIMIT %s OFFSET %s
            """,
            (user_id, limit, skip),
            fetch_all=True
        )
        return favorites
    
    @staticmethod
    def is_favorited(user_id: int, post_id: int):
        favorite = execute_query(
            "SELECT id FROM favorites WHERE user_id = %s AND post_id = %s",
            (user_id, post_id),
            fetch_one=True
        )
        return favorite is not None