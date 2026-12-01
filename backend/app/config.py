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

    # Google Sign-In & Sync Auth
    GOOGLE_CLIENT_ID: str = os.getenv("GOOGLE_CLIENT_ID", "")
    AUTH_SECRET: str = os.getenv("AUTH_SECRET", "maki_study_local_sync_secret_2026")
    
    # Paths
    DATA_DIR: Path = PROJECT_ROOT / "data"
    DATABASE_PATH: Path = DATA_DIR / "db" / "maki_study.db"
    ACADEMIC_VAULT_PATH: Path = DATA_DIR / "academic_vault"
    EXTRACTED_IMAGES_PATH: Path = DATA_DIR / "extracted_images"
    EXPORT_PDF_PATH: Path = DATA_DIR / "exported_pdfs"

    def __init__(self):
        # Fallback for DATABASE_PATH if running in isolated backend folder (e.g. Vercel services)
        if not self.DATABASE_PATH.exists():
            local_backend_db = BASE_DIR / "data" / "db" / "maki_study.db"
            if local_backend_db.exists():
                self.DATA_DIR = BASE_DIR / "data"
                self.DATABASE_PATH = local_backend_db
                self.ACADEMIC_VAULT_PATH = self.DATA_DIR / "academic_vault"
                self.EXTRACTED_IMAGES_PATH = self.DATA_DIR / "extracted_images"
                self.EXPORT_PDF_PATH = self.DATA_DIR / "exported_pdfs"

        # On Vercel / Serverless environments, copy database to /tmp for read/write support
        if os.getenv("VERCEL") or os.getenv("AWS_LAMBDA_FUNCTION_NAME"):
            tmp_db = Path("/tmp/maki_study.db")
            if not tmp_db.exists() and self.DATABASE_PATH.exists():
                try:
                    import shutil
                    shutil.copy2(self.DATABASE_PATH, tmp_db)
                except Exception:
                    pass
            if tmp_db.exists():
                self.DATABASE_PATH = tmp_db
            self.EXPORT_PDF_PATH = Path("/tmp/exported_pdfs")

    def ensure_directories(self):
        try:
            self.DATA_DIR.mkdir(parents=True, exist_ok=True)
            self.DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
            self.ACADEMIC_VAULT_PATH.mkdir(parents=True, exist_ok=True)
            self.EXTRACTED_IMAGES_PATH.mkdir(parents=True, exist_ok=True)
            self.EXPORT_PDF_PATH.mkdir(parents=True, exist_ok=True)
        except (OSError, PermissionError):
            pass

settings = Settings()
settings.ensure_directories()
