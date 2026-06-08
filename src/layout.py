from __future__ import annotations

from collections import defaultdict

from .models import LayoutElement, OCRToken
from .ocr import group_tokens_by_line


def detect_layout(
    tokens: list[OCRToken],
    image_size: tuple[int, int],
    *,
    document_type: str = "unknown",
    semantic_layout: list[LayoutElement] | None = None,
) -> list[LayoutElement]:
    width, height = image_size
    elements: list[LayoutElement] = []
    if semantic_layout:
        elements.extend(semantic_layout)

    if not tokens:
        elements.extend(_default_page_regions(width, height))
        return _dedupe_elements(elements)

    top_tokens = [token for token in tokens if token.bbox[1] <= height * 0.14]
    bottom_tokens = [token for token in tokens if token.bbox[3] >= height * 0.86]
    middle_tokens = [token for token in tokens if height * 0.14 < token.bbox[1] < height * 0.86]

    if top_tokens:
        elements.append(LayoutElement("header", _union_boxes([token.bbox for token in top_tokens]), 0.82))
    if bottom_tokens:
        elements.append(LayoutElement("footer", _union_boxes([token.bbox for token in bottom_tokens]), 0.78))
    if middle_tokens:
        elements.extend(_paragraph_regions(middle_tokens))

    table = _table_candidate(tokens)
    if table:
        elements.append(table)

    if document_type == "form":
        elements.extend(_form_regions(tokens))

    return _dedupe_elements(elements)


def _default_page_regions(width: int, height: int) -> list[LayoutElement]:
    return [
        LayoutElement("header", [0, 0, width, int(height * 0.14)], 0.45),
        LayoutElement("paragraph", [0, int(height * 0.14), width, int(height * 0.86)], 0.35),
        LayoutElement("footer", [0, int(height * 0.86), width, height], 0.45),
    ]


def _paragraph_regions(tokens: list[OCRToken]) -> list[LayoutElement]:
    by_label: dict[str, list[OCRToken]] = defaultdict(list)
    for token in tokens:
        by_label[token.label or "paragraph"].append(token)

    elements: list[LayoutElement] = []
    for label, grouped_tokens in by_label.items():
        if len(grouped_tokens) < 2:
            continue
        mapped = {
            "question": "form field",
            "answer": "key-value pair",
            "header": "title",
            "other": "paragraph",
        }.get(label, "paragraph")
        elements.append(LayoutElement(mapped, _union_boxes([token.bbox for token in grouped_tokens]), 0.66))
    return elements


def _table_candidate(tokens: list[OCRToken]) -> LayoutElement | None:
    lines = group_tokens_by_line(tokens)
    candidate_boxes = []
    for line in lines:
        text = " ".join(token.text.lower() for token in line)
        number_count = sum(any(char.isdigit() for char in token.text) for token in line)
        has_table_word = any(word in text for word in ("qty", "quantity", "unit", "price", "amount", "subtotal", "description", "item"))
        if number_count >= 2 or has_table_word:
            candidate_boxes.extend(token.bbox for token in line)
    if len(candidate_boxes) < 6:
        return None
    return LayoutElement("line-item table", _union_boxes(candidate_boxes), 0.72)


def _form_regions(tokens: list[OCRToken]) -> list[LayoutElement]:
    elements: list[LayoutElement] = []
    for token in tokens:
        lowered = token.text.lower()
        if lowered in {"yes", "no"} or "[]" in lowered or lowered in {"☐", "☑"}:
            elements.append(LayoutElement("checkbox", token.bbox, 0.55))
    return elements


def _union_boxes(boxes: list[list[int]]) -> list[int]:
    if not boxes:
        return [0, 0, 0, 0]
    return [
        min(box[0] for box in boxes),
        min(box[1] for box in boxes),
        max(box[2] for box in boxes),
        max(box[3] for box in boxes),
    ]


def _dedupe_elements(elements: list[LayoutElement]) -> list[LayoutElement]:
    seen: set[tuple[str, tuple[int, int, int, int]]] = set()
    unique: list[LayoutElement] = []
    for element in elements:
        key = (element.label, tuple(element.bbox))
        if key in seen:
            continue
        seen.add(key)
        unique.append(element)
    return unique

