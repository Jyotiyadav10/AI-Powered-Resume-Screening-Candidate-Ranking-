import os
from pathlib import Path
UPLOAD_DIR = Path("data/resumes")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
ALLOWED_EXT = {".pdf", ".docx", ".doc"}
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
