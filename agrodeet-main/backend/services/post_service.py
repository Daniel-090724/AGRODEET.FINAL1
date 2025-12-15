from fastapi import HTTPException, status
from schemas.post_schemas import PostCreate, PostUpdate
from database import execute_query

class PostService:
    
    @staticmethod
    def create_post(user_id: int, post_data: PostCreate):
        # Insert post
        execute_query(
            """
            INSERT INTO posts (user_id, title, content, image_url, category, created_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            """,
            (user_id, post_data.title, post_data.content, 
             post_data.image_url, post_data.category)
        )
        
        post_id = execute_query(
            "SELECT LAST_INSERT_ID() as id",
            fetch_one=True
        )['id']
        
        return PostService.get_post_by_id(post_id, user_id)
    
    @staticmethod
    def get_post_by_id(post_id: int, current_user_id: int = None):
        post = execute_query(
            """
            SELECT p.*, u.username, u.profile_picture as user_profile_picture,
                   (SELECT COUNT(*) FROM favorites f WHERE f.post_id = p.id AND f.user_id = %s) as is_favorited
            FROM posts p
            JOIN users u ON p.user_id = u.id
            WHERE p.id = %s
            """,
            (current_user_id, post_id) if current_user_id else (0, post_id),
            fetch_one=True
        )
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        return post
    
    @staticmethod
    def get_all_posts(skip: int = 0, limit: int = 100, 
                      category: str = None, user_id: int = None,
                      current_user_id: int = None):
        query = """
            SELECT p.*, u.username, u.profile_picture as user_profile_picture,
                   (SELECT COUNT(*) FROM favorites f WHERE f.post_id = p.id AND f.user_id = %s) as is_favorited
            FROM posts p
            JOIN users u ON p.user_id = u.id
            WHERE 1=1
        """
        params = [current_user_id or 0]
        
        if category:
            query += " AND p.category = %s"
            params.append(category)
        
        if user_id:
            query += " AND p.user_id = %s"
            params.append(user_id)
        
        query += " ORDER BY p.created_at DESC LIMIT %s OFFSET %s"
        params.extend([limit, skip])
        
        posts = execute_query(query, tuple(params), fetch_all=True)
        return posts
    
    @staticmethod
    def update_post(post_id: int, user_id: int, post_data: PostUpdate):
        # Check ownership
        post = execute_query(
            "SELECT user_id FROM posts WHERE id = %s",
            (post_id,),
            fetch_one=True
        )
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check if user is owner or admin
        user = execute_query(
            "SELECT is_admin FROM users WHERE id = %s",
            (user_id,),
            fetch_one=True
        )
        
        if post['user_id'] != user_id and (not user or not user['is_admin']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this post"
            )
        
        # Build update query
        update_fields = []
        params = []
        
        if post_data.title is not None:
            update_fields.append("title = %s")
            params.append(post_data.title)
        
        if post_data.content is not None:
            update_fields.append("content = %s")
            params.append(post_data.content)
        
        if post_data.image_url is not None:
            update_fields.append("image_url = %s")
            params.append(post_data.image_url)
        
        if post_data.category is not None:
            update_fields.append("category = %s")
            params.append(post_data.category)
        
        if update_fields:
            params.append(post_id)
            execute_query(
                f"""
                UPDATE posts 
                SET {', '.join(update_fields)}
                WHERE id = %s
                """,
                params
            )
        
        return PostService.get_post_by_id(post_id, user_id)
    
    @staticmethod
    def delete_post(post_id: int, user_id: int):
        # Check ownership
        post = execute_query(
            "SELECT user_id FROM posts WHERE id = %s",
            (post_id,),
            fetch_one=True
        )
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Check if user is owner or admin
        user = execute_query(
            "SELECT is_admin FROM users WHERE id = %s",
            (user_id,),
            fetch_one=True
        )
        
        if post['user_id'] != user_id and (not user or not user['is_admin']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this post"
            )
        
        execute_query(
            "DELETE FROM posts WHERE id = %s",
            (post_id,)
        )
        
        return {"message": "Post deleted successfully"}
    
    @staticmethod
    def increment_like_count(post_id: int):
        execute_query(
            "UPDATE posts SET like_count = like_count + 1 WHERE id = %s",
            (post_id,)
        )
    
    @staticmethod
    def decrement_like_count(post_id: int):
        execute_query(
            "UPDATE posts SET like_count = GREATEST(like_count - 1, 0) WHERE id = %s",
            (post_id,)
        )