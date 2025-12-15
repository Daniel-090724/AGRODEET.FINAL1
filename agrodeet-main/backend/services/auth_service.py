from fastapi import HTTPException, status
from datetime import timedelta
import security
from schemas.auth_schemas import UserRegister, UserLogin
from database import execute_query
from config import settings

class AuthService:
    
    @staticmethod
    def register_user(user_data: UserRegister):
        # Check if user exists
        existing = execute_query(
            "SELECT id FROM users WHERE email = %s OR username = %s",
            (user_data.email, user_data.username),
            fetch_one=True
        )
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User already exists"
            )
        
        # Hash password
        hashed_password = security.get_password_hash(user_data.password)
        
        # Create user
        execute_query(
            """
            INSERT INTO users (username, email, password_hash, full_name, created_at)
            VALUES (%s, %s, %s, %s, NOW())
            """,
            (user_data.username, user_data.email, hashed_password, user_data.full_name)
        )
        
        # Get created user
        user = execute_query(
            "SELECT id, username, email, full_name, is_admin FROM users WHERE email = %s",
            (user_data.email,),
            fetch_one=True
        )
        
        return user
    
    @staticmethod
    def login_user(login_data: UserLogin):
        # Get user
        user = execute_query(
            "SELECT id, username, email, password_hash, is_admin FROM users WHERE email = %s",
            (login_data.email,),
            fetch_one=True
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Verify password
        if not security.verify_password(login_data.password, user['password_hash']):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid credentials"
            )
        
        # Check if user is active
        is_active = execute_query(
            "SELECT is_active FROM users WHERE id = %s",
            (user['id'],),
            fetch_one=True
        )
        
        if not is_active or not is_active['is_active']:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive"
            )
        
        # Create token
        token_data = {
            "sub": user['email'],
            "user_id": user['id'],
            "username": user['username']
        }
        
        access_token = security.create_access_token(
            data=token_data,
            expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user_id": user['id'],
            "username": user['username'],
            "is_admin": user['is_admin']
        }
    
    @staticmethod
    def get_current_user(token: str):
        payload = security.verify_token(token)
        
        user = execute_query(
            "SELECT id, username, email, is_admin, is_active FROM users WHERE id = %s",
            (payload.get("user_id"),),
            fetch_one=True
        )
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        if not user['is_active']:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User account is inactive"
            )
        
        return user