from __future__ import annotations

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_DIR = PROJECT_ROOT / "dataset"
STORAGE_DIR = PROJECT_ROOT / "storage"
PROCESSED_DIR = STORAGE_DIR / "processed"
EXPORTS_DIR = PROJECT_ROOT / "exports"
DB_PATH = STORAGE_DIR / "documents.db"

SUPPORTED_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp", ".webp"}
SUPPORTED_UPLOAD_SUFFIXES = SUPPORTED_IMAGE_SUFFIXES | {".pdf"}


def ensure_project_dirs() -> None:
    for path in (DATASET_DIR, STORAGE_DIR, PROCESSED_DIR, EXPORTS_DIR):
        path.mkdir(parents=True, exist_ok=True)

