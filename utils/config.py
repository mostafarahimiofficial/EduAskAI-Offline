"""Simple application configuration."""

import os

from dotenv import load_dotenv

APP_FOLDER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(APP_FOLDER, ".env"))

MODEL_FOLDER = os.path.join(APP_FOLDER, "models")
MODEL_PATH = os.getenv(
    "EDUASKAI_MODEL_PATH",
    os.path.join(MODEL_FOLDER, "Qwen3-1.7B-Q4_K_M.gguf"),
)
PDF_FOLDER = os.path.join(APP_FOLDER, "data", "pdfs")
DATABASE_FOLDER = os.path.join(APP_FOLDER, "database")
PDF_INDEX_PATH = os.path.join(DATABASE_FOLDER, "pdf_chunks.json")


def ensure_data_folders():
    """Create folders used to store PDFs, the text index, and the model."""
    os.makedirs(PDF_FOLDER, exist_ok=True)
    os.makedirs(DATABASE_FOLDER, exist_ok=True)
    os.makedirs(MODEL_FOLDER, exist_ok=True)
