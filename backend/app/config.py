import os
from pydantic import BaseModel
from dotenv import load_dotenv

# Load .env file from project root or backend folder
load_dotenv()
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))


class Settings(BaseModel):
    PROJECT_NAME: str = "FareWise AI"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    DEBUG: bool = True
    
    # LLM Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    LLM_PROVIDER: str = os.getenv("LLM_PROVIDER", "gemini") # "gemini" or "openai"
    
    # OSRM Service URL (Public demo server or local instance)
    OSRM_API_URL: str = os.getenv("OSRM_API_URL", "https://router.project-osrm.org")
    
    # Database
    DATABASE_PATH: str = os.path.join(os.path.dirname(__file__), "data", "farewise.db")
    MODEL_PATH: str = os.path.join(os.path.dirname(__file__), "..", "ml", "models", "surge_model.joblib")


settings = Settings()
