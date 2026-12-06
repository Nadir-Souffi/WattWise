import os
from pathlib import Path

from dotenv import load_dotenv

# backend/ folder (this file is backend/app/core/config.py, so go up 2 levels)
BASE_DIR = Path(__file__).resolve().parents[2]
PROJECT_ROOT = BASE_DIR.parent
UPLOAD_DIR = BASE_DIR / "uploads"

load_dotenv(PROJECT_ROOT / ".env")   # reads bill-insight/.env if it exists

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB

# allowed content types -> file extension to save with
ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "application/pdf": ".pdf",
}

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

# --- RAG (knowledge base) ---
KB_DIR = PROJECT_ROOT / "data" / "knowledge_base"
INDEX_DIR = BASE_DIR / "kb_index"          # generated files, not committed
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "paraphrase-multilingual-MiniLM-L12-v2")
RAG_TOP_K = 5          # how many passages we retrieve
RAG_MIN_SCORE = 0.30   # below this similarity, a passage is considered irrelevant