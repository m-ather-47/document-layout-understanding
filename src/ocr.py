from __future__ import annotations

import shutil
from typing import Iterable

from PIL import Image

from .models import OCRToken


def tesseract_available() -> bool:
    if shutil.which("tesseract") is None:
        return False
    try:
        import pytesseract  # noqa: F401
    except Exception:
        return False
    return True


def run_ocr(
    image: Image.Image,
    *,
    engine: str = "auto",
    annotation_tokens: Iterable[OCRToken] | None = None,
) -> tuple[list[OCRToken], str]:
    if engine in {"auto", "dataset"} and annotation_tokens:
        return list(annotation_tokens), "dataset annotations"

    if engine in {"auto", "tesseract"} and tesseract_available():
        return _run_tesseract(image), "tesseract"

    if engine == "dataset":
        return [], "dataset annotations unavailable"

    return [], "no OCR engine available"


def _run_tesseract(image: Image.Image) -> list[OCRToken]:
    import pytesseract
    from pytesseract import Output

    data = pytesseract.image_to_data(image, output_type=Output.DICT)
    tokens: list[OCRToken] = []
    for idx, text in enumerate(data.get("text", [])):
        cleaned = str(text).strip()
        if not cleaned:
            continue
        try:
            confidence = float(data["conf"][idx]) / 100
        except Exception:
            confidence = 0.0
        if confidence < 0:
            confidence = 0.0
        x, y = int(data["left"][idx]), int(data["top"][idx])
        w, h = int(data["width"][idx]), int(data["height"][idx])
        tokens.append(OCRToken(cleaned, [x, y, x + w, y + h], confidence))
    return tokens


def tokens_to_text(tokens: list[OCRToken]) -> str:
    return "\n".join(lines_from_tokens(tokens))


def lines_from_tokens(tokens: list[OCRToken], y_tolerance: int = 12) -> list[str]:
    grouped = group_tokens_by_line(tokens, y_tolerance=y_tolerance)
    return [" ".join(token.text for token in line) for line in grouped]


def group_tokens_by_line(tokens: list[OCRToken], y_tolerance: int = 12) -> list[list[OCRToken]]:
    ordered = sorted(tokens, key=lambda token: (token.bbox[1], token.bbox[0]))
    lines: list[list[OCRToken]] = []
    line_centers: list[float] = []
    for token in ordered:
        center_y = (token.bbox[1] + token.bbox[3]) / 2
        match_idx = None
        for idx, existing_y in enumerate(line_centers):
            if abs(existing_y - center_y) <= y_tolerance:
                match_idx = idx
                break
        if match_idx is None:
            lines.append([token])
            line_centers.append(center_y)
        else:
            lines[match_idx].append(token)
            line_centers[match_idx] = (line_centers[match_idx] + center_y) / 2
    for line in lines:
        line.sort(key=lambda token: token.bbox[0])
    return lines

