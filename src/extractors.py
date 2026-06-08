from __future__ import annotations

import re
from typing import Any

from .models import FieldValue, OCRToken
from .ocr import lines_from_tokens


FIELD_PATTERNS = {
    "invoice_number": r"(?:invoice\s*(?:no\.?|number|#)|inv)\s*[:#-]?\s*([A-Z0-9][A-Z0-9\-\/]+)",
    "invoice_date": r"(?:invoice\s*)?date\s*[:#-]?\s*([0-9]{1,4}[\/\-.][0-9]{1,2}[\/\-.][0-9]{1,4})",
    "due_date": r"due\s*date\s*[:#-]?\s*([0-9]{1,4}[\/\-.][0-9]{1,2}[\/\-.][0-9]{1,4})",
    "tax_number": r"(?:tax\s*(?:id|number|no\.?)|vat)\s*[:#-]?\s*([A-Z0-9\-\/]+)",
    "subtotal": r"subtotal\s*[:#-]?\s*([$A-Z]{0,4}\s*[0-9][0-9,]*\.?[0-9]*)",
    "tax": r"(?:tax|vat)\s*[:#-]?\s*([$A-Z]{0,4}\s*[0-9][0-9,]*\.?[0-9]*)",
    "discount": r"discount\s*[:#-]?\s*([$A-Z]{0,4}\s*[0-9][0-9,]*\.?[0-9]*)",
    "total": r"(?:^|\n)\s*(?:grand\s+total|amount\s+due|balance\s+due|total)\s*[:#-]?\s*([$A-Z]{0,4}\s*[0-9][0-9,]*\.?[0-9]*)",
    "payment_method": r"(?:payment\s*method|paid\s*by|method)\s*[:#-]?\s*([A-Za-z ]{3,30})",
}


def extract_fields(
    tokens: list[OCRToken],
    *,
    document_type: str,
    annotation_fields: dict[str, FieldValue] | None = None,
) -> dict[str, FieldValue]:
    fields: dict[str, FieldValue] = {}
    if annotation_fields:
        fields.update(annotation_fields)

    text = "\n".join(lines_from_tokens(tokens))
    normalized = re.sub(r"[ \t]+", " ", text)
    for name, pattern in FIELD_PATTERNS.items():
        if name in fields:
            continue
        match = re.search(pattern, normalized, flags=re.IGNORECASE)
        if match:
            fields[name] = FieldValue(name=name, value=match.group(1).strip(), confidence=0.76)

    if document_type == "invoice":
        _extract_party_names(lines_from_tokens(tokens), fields)
    elif document_type == "receipt":
        _extract_receipt_fields(lines_from_tokens(tokens), fields)
    elif document_type == "form":
        _extract_colon_pairs(lines_from_tokens(tokens), fields)

    return fields


def extract_line_items(
    tokens: list[OCRToken],
    *,
    annotation_line_items: list[dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    if annotation_line_items is not None:
        return annotation_line_items

    items: list[dict[str, Any]] = []
    money_pattern = re.compile(r"[-+]?\$?\s*\d[\d,]*(?:\.\d{2})?")
    for line in lines_from_tokens(tokens):
        if ":" in line:
            continue
        values = money_pattern.findall(line)
        if len(values) < 2:
            continue
        cleaned = line
        for value in values:
            cleaned = cleaned.replace(value, " ")
        description = re.sub(r"\s+", " ", cleaned).strip(" -:|")
        if not description or len(description) < 3:
            continue
        numeric = [_amount_to_float(value) for value in values]
        numeric = [value for value in numeric if value is not None]
        if len(numeric) < 2:
            continue
        quantity = numeric[0] if numeric[0] < 100 else 1
        unit_price = numeric[-2] if len(numeric) >= 3 else None
        total = numeric[-1]
        items.append(
            {
                "description": description,
                "quantity": quantity,
                "unit_price": unit_price,
                "total": total,
            }
        )
    return items[:50]


def _extract_party_names(lines: list[str], fields: dict[str, FieldValue]) -> None:
    for idx, line in enumerate(lines):
        lowered = line.lower()
        if "bill to" in lowered and idx + 1 < len(lines):
            fields.setdefault("customer_name", FieldValue("customer_name", lines[idx + 1].strip(), 0.65))
        if "from" == lowered.strip(": ").lower() and idx + 1 < len(lines):
            fields.setdefault("vendor_name", FieldValue("vendor_name", lines[idx + 1].strip(), 0.65))
    if "vendor_name" not in fields and lines:
        fields["vendor_name"] = FieldValue("vendor_name", lines[0].strip(), 0.45)


def _extract_receipt_fields(lines: list[str], fields: dict[str, FieldValue]) -> None:
    if lines and "store_name" not in fields:
        fields["store_name"] = FieldValue("store_name", lines[0].strip(), 0.55)
    joined = "\n".join(lines)
    date = re.search(r"([0-9]{1,4}[\/\-.][0-9]{1,2}[\/\-.][0-9]{1,4})", joined)
    if date and "receipt_date" not in fields:
        fields["receipt_date"] = FieldValue("receipt_date", date.group(1), 0.72)


def _extract_colon_pairs(lines: list[str], fields: dict[str, FieldValue]) -> None:
    for line in lines:
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key or not value or len(key) > 60:
            continue
        name = _normalize_field_name(key)
        fields.setdefault(name, FieldValue(name, value, 0.58))


def _normalize_field_name(value: str) -> str:
    cleaned = "".join(char.lower() if char.isalnum() else "_" for char in value.strip())
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return cleaned.strip("_") or "field"


def _amount_to_float(value: str) -> float | None:
    cleaned = re.sub(r"[^0-9.\-]", "", value)
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None
