import os
import sys
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

PROJECT_ROOT = BASE_DIR.parent



# Load .env file
load_dotenv(BASE_DIR / ".env")

class Settings:
    PROJECT_NAME: str = "MAKI Study"
    PROJECT_VERSION: str = "1.0.0"
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    
    # Server
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    CORS_ORIGINS: list[str] = [
        origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000,http://127.0.0.1:5173").split(",")
    ]
    
    # AI Engine
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    GEMINI_RATE_LIMIT_RPM: int = 12  # Below 15 RPM free limit
    
    # Paths
    DATA_DIR: Path = PROJECT_ROOT / "data"
    DATABASE_PATH: Path = DATA_DIR / "db" / "maki_study.db"
    ACADEMIC_VAULT_PATH: Path = DATA_DIR / "academic_vault"
    EXTRACTED_IMAGES_PATH: Path = DATA_DIR / "extracted_images"
    EXPORT_PDF_PATH: Path = DATA_DIR / "exported_pdfs"

    def ensure_directories(self):
        self.DATA_DIR.mkdir(parents=True, exist_ok=True)
        self.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.ACADEMIC_VAULT_PATH.mkdir(parents=True, exist_ok=True)
        self.EXTRACTED_IMAGES_PATH.mkdir(parents=True, exist_ok=True)
        self.EXPORT_PDF_PATH.mkdir(parents=True, exist_ok=True)

settings = Settings()
settings.ensure_directories()
