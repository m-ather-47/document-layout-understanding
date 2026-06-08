from __future__ import annotations

import io
from pathlib import Path

from PIL import Image, ImageOps

from .config import SUPPORTED_IMAGE_SUFFIXES


def load_pages_from_bytes(file_name: str, data: bytes) -> list[Image.Image]:
    suffix = Path(file_name).suffix.lower()
    if suffix == ".pdf":
        return _load_pdf_pages(data)
    if suffix in SUPPORTED_IMAGE_SUFFIXES:
        return [_load_image(data)]
    raise ValueError(f"Unsupported file type: {suffix or 'unknown'}")


def load_pages_from_path(path: Path) -> list[Image.Image]:
    return load_pages_from_bytes(path.name, path.read_bytes())


def _load_image(data: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(data))
    image = ImageOps.exif_transpose(image)
    if image.mode not in {"RGB", "RGBA"}:
        image = image.convert("RGB")
    if image.mode == "RGBA":
        background = Image.new("RGB", image.size, "white")
        background.paste(image, mask=image.getchannel("A"))
        return background
    return image


def _load_pdf_pages(data: bytes, zoom: float = 2.0) -> list[Image.Image]:
    try:
        import fitz
    except Exception as exc:  # pragma: no cover - depends on optional package
        raise RuntimeError("PDF support requires PyMuPDF. Install requirements.txt.") from exc

    pages: list[Image.Image] = []
    doc = fitz.open(stream=data, filetype="pdf")
    matrix = fitz.Matrix(zoom, zoom)
    for page in doc:
        pixmap = page.get_pixmap(matrix=matrix, alpha=False)
        image = Image.open(io.BytesIO(pixmap.tobytes("png"))).convert("RGB")
        pages.append(image)
    return pages

