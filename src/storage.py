from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image

from .config import DB_PATH, PROCESSED_DIR, ensure_project_dirs
from .models import DocumentResult


def init_storage() -> None:
    ensure_project_dirs()
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                file_name TEXT NOT NULL,
                document_type TEXT NOT NULL,
                confidence REAL NOT NULL,
                created_at TEXT NOT NULL,
                json_path TEXT NOT NULL,
                image_path TEXT,
                text TEXT NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_documents_type ON documents(document_type)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_documents_created ON documents(created_at)")


def save_result(result: DocumentResult, preview_image: Image.Image | None = None) -> None:
    init_storage()
    doc_dir = PROCESSED_DIR / result.document_id
    doc_dir.mkdir(parents=True, exist_ok=True)
    json_path = doc_dir / "result.json"
    json_path.write_text(json.dumps(result.to_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
    image_path: Path | None = None
    if preview_image is not None:
        image_path = doc_dir / "preview.png"
        preview_image.save(image_path)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            INSERT OR REPLACE INTO documents
            (id, file_name, document_type, confidence, created_at, json_path, image_path, text)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                result.document_id,
                result.file_name,
                result.document_type,
                result.classification_confidence,
                datetime.now(timezone.utc).isoformat(),
                str(json_path),
                str(image_path) if image_path else None,
                result.text,
            ),
        )


def search_results(query: str = "", document_type: str = "all", limit: int = 100) -> list[dict]:
    init_storage()
    sql = "SELECT id, file_name, document_type, confidence, created_at, json_path, image_path FROM documents"
    clauses = []
    params: list[object] = []
    if query:
        clauses.append("(file_name LIKE ? OR text LIKE ?)")
        params.extend([f"%{query}%", f"%{query}%"])
    if document_type != "all":
        clauses.append("document_type = ?")
        params.append(document_type)
    if clauses:
        sql += " WHERE " + " AND ".join(clauses)
    sql += " ORDER BY created_at DESC LIMIT ?"
    params.append(limit)
    with sqlite3.connect(DB_PATH) as conn:
        conn.row_factory = sqlite3.Row
        return [dict(row) for row in conn.execute(sql, params).fetchall()]


def load_result(document_id: str) -> dict | None:
    init_storage()
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT json_path FROM documents WHERE id = ?", (document_id,)).fetchone()
    if not row:
        return None
    path = Path(row[0])
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))

