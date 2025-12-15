from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from schemas.auth_schemas import UserRegister, UserLogin, Token
import services.auth_service as auth_service

router = APIRouter(prefix="/auth", tags=["Authentication"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")

@router.post("/register", response_model=Token)
def register(user_data: UserRegister):
    """
    Register a new user
    """
    user = auth_service.AuthService.register_user(user_data)
    return auth_service.AuthService.login_user(
        UserLogin(email=user['email'], password=user_data.password)
    )

@router.post("/login", response_model=Token)
def login(login_data: UserLogin):
    """
    User login
    """
    return auth_service.AuthService.login_user(login_data)

@router.get("/me")
def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    Get current user information
    """
    return auth_service.AuthService.get_current_user(token)