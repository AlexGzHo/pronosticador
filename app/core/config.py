import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME: str = "AI Sports Betting Predictor"
    PROJECT_VERSION: str = "1.0.0"
    
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    SECRET_KEY: str = os.getenv("SECRET_KEY", "supersecretkey")
    
    DATABASE_URL: str = "sqlite:///./pronosticador.db"

settings = Settings()
