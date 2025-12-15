from fastapi import HTTPException, status
from schemas.comment_schemas import CommentCreate, CommentUpdate
from database import execute_query

class CommentService:
    
    @staticmethod
    def create_comment(user_id: int, comment_data: CommentCreate):
        # Check if post exists
        post = execute_query(
            "SELECT id FROM posts WHERE id = %s",
            (comment_data.post_id,),
            fetch_one=True
        )
        
        if not post:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )
        
        # Insert comment
        execute_query(
            """
            INSERT INTO comments (post_id, user_id, content, created_at)
            VALUES (%s, %s, %s, NOW())
            """,
            (comment_data.post_id, user_id, comment_data.content)
        )
        
        # Update post comment count
        execute_query(
            "UPDATE posts SET comment_count = comment_count + 1 WHERE id = %s",
            (comment_data.post_id,)
        )
        
        # Get created comment
        comment_id = execute_query(
            "SELECT LAST_INSERT_ID() as id",
            fetch_one=True
        )['id']
        
        return CommentService.get_comment_by_id(comment_id)
    
    @staticmethod
    def get_comment_by_id(comment_id: int):
        comment = execute_query(
            """
            SELECT c.*, u.username, u.profile_picture as user_profile_picture
            FROM comments c
            JOIN users u ON c.user_id = u.id
            WHERE c.id = %s
            """,
            (comment_id,),
            fetch_one=True
        )
        
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comment not found"
            )
        
        return comment
    
    @staticmethod
    def get_comments_by_post(post_id: int, skip: int = 0, limit: int = 100):
        comments = execute_query(
            """
            SELECT c.*, u.username, u.profile_picture as user_profile_picture
            FROM comments c
            JOIN users u ON c.user_id = u.id
            WHERE c.post_id = %s
            ORDER BY c.created_at ASC
            LIMIT %s OFFSET %s
            """,
            (post_id, limit, skip),
            fetch_all=True
        )
        return comments
    
    @staticmethod
    def update_comment(comment_id: int, user_id: int, comment_data: CommentUpdate):
        # Check ownership
        comment = execute_query(
            "SELECT user_id FROM comments WHERE id = %s",
            (comment_id,),
            fetch_one=True
        )
        
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comment not found"
            )
        
        if comment['user_id'] != user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to update this comment"
            )
        
        if comment_data.content:
            execute_query(
                "UPDATE comments SET content = %s WHERE id = %s",
                (comment_data.content, comment_id)
            )
        
        return CommentService.get_comment_by_id(comment_id)
    
    @staticmethod
    def delete_comment(comment_id: int, user_id: int):
        # Check ownership
        comment = execute_query(
            "SELECT user_id, post_id FROM comments WHERE id = %s",
            (comment_id,),
            fetch_one=True
        )
        
        if not comment:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Comment not found"
            )
        
        # Check if user is owner or admin
        user = execute_query(
            "SELECT is_admin FROM users WHERE id = %s",
            (user_id,),
            fetch_one=True
        )
        
        if comment['user_id'] != user_id and (not user or not user['is_admin']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to delete this comment"
            )
        
        # Delete comment
        execute_query(
            "DELETE FROM comments WHERE id = %s",
            (comment_id,)
        )
        
        # Update post comment count
        if comment['post_id']:
            execute_query(
                "UPDATE posts SET comment_count = GREATEST(comment_count - 1, 0) WHERE id = %s",
                (comment['post_id'],)
            )
        
        return {"message": "Comment deleted successfully"}