from __future__ import annotations

import uuid
from typing import Any

from PIL import Image

from .classification import classify_document
from .extractors import extract_fields, extract_line_items
from .layout import detect_layout
from .models import DocumentResult, OCRToken
from .ocr import run_ocr, tokens_to_text
from .preprocess import preprocess_image
from .validation import validate_extraction


def process_document(
    *,
    file_name: str,
    pages: list[Image.Image],
    ocr_engine: str = "auto",
    preprocess_options: dict[str, bool] | None = None,
    sample_payload: dict[str, Any] | None = None,
    manual_text: str = "",
) -> tuple[DocumentResult, Image.Image]:
    if not pages:
        raise ValueError("No pages were provided.")

    preprocess_options = preprocess_options or {}
    processed_pages = [preprocess_image(page, **preprocess_options) for page in pages]
    first_page = processed_pages[0]

    annotation_tokens = (sample_payload or {}).get("tokens") or None
    tokens, ocr_source = run_ocr(first_page, engine=ocr_engine, annotation_tokens=annotation_tokens)
    if not tokens and manual_text.strip():
        tokens = _tokens_from_text(manual_text, first_page.size)
        ocr_source = "manual text"

    text = tokens_to_text(tokens)
    hint = (sample_payload or {}).get("document_type")
    document_type, classification_confidence = classify_document(text or manual_text, hint=hint)

    semantic_layout = (sample_payload or {}).get("semantic_layout") or None
    layout_elements = detect_layout(
        tokens,
        first_page.size,
        document_type=document_type,
        semantic_layout=semantic_layout,
    )
    annotation_fields = (sample_payload or {}).get("fields") or None
    fields = extract_fields(tokens, document_type=document_type, annotation_fields=annotation_fields)
    line_items = extract_line_items(tokens, annotation_line_items=(sample_payload or {}).get("line_items"))
    validation = validate_extraction(fields, line_items, document_type=document_type)

    result = DocumentResult(
        document_id=str(uuid.uuid4()),
        file_name=file_name,
        document_type=document_type,
        classification_confidence=classification_confidence,
        page_count=len(pages),
        text=text,
        ocr_tokens=tokens,
        layout_elements=layout_elements,
        fields=fields,
        line_items=line_items,
        validation=validation,
        metadata={
            "ocr_source": ocr_source,
            "preprocess_options": preprocess_options,
            "sample_document_type": hint,
        },
    )
    return result, first_page


def _tokens_from_text(text: str, image_size: tuple[int, int]) -> list[OCRToken]:
    width, _ = image_size
    x = 64
    y = 64
    line_height = 28
    tokens: list[OCRToken] = []
    for line in text.splitlines():
        cursor = x
        for word in line.split():
            token_width = max(28, min(width - cursor - 20, len(word) * 9))
            tokens.append(OCRToken(word, [cursor, y, cursor + token_width, y + 18], 0.5))
            cursor += token_width + 8
        y += line_height
    return tokens
