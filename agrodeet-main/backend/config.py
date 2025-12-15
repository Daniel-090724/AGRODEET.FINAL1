import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "mysql://root:@localhost/agrodeet")
    
    # JWT
    SECRET_KEY = os.getenv("SECRET_KEY", "clave-secreta-agrodeet-2024")
    ALGORITHM = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "60"))
    
    # App
    DEBUG = os.getenv("DEBUG", "True") == "True"
    APP_NAME = "Agrodeet API"

settings = Settings()