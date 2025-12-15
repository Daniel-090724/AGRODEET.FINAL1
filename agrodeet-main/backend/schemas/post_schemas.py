from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class PostBase(BaseModel):
    title: str
    content: str
    image_url: Optional[str] = None
    category: Optional[str] = None

class PostCreate(PostBase):
    pass

class PostUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    image_url: Optional[str] = None
    category: Optional[str] = None

class PostResponse(PostBase):
    id: int
    user_id: int
    username: str
    user_profile_picture: Optional[str] = None
    like_count: int = 0
    comment_count: int = 0
    is_favorited: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True