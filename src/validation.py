from __future__ import annotations

import re
from datetime import datetime

from .models import FieldValue, ValidationIssue


DATE_FORMATS = ("%Y-%m-%d", "%d-%m-%Y", "%m-%d-%Y", "%Y/%m/%d", "%d/%m/%Y", "%m/%d/%Y")


def validate_extraction(
    fields: dict[str, FieldValue],
    line_items: list[dict],
    *,
    document_type: str = "unknown",
) -> list[ValidationIssue]:
    issues: list[ValidationIssue] = []
    _validate_dates(fields, issues)
    _validate_amounts(fields, line_items, issues)
    _validate_required(fields, issues, document_type)
    return issues


def _validate_required(fields: dict[str, FieldValue], issues: list[ValidationIssue], document_type: str) -> None:
    if document_type in {"invoice", "receipt"} and "total" not in fields and "amount_due" not in fields:
        issues.append(ValidationIssue("warning", "No total amount was detected.", "total"))


def _validate_dates(fields: dict[str, FieldValue], issues: list[ValidationIssue]) -> None:
    for name in ("invoice_date", "due_date", "receipt_date", "date"):
        field = fields.get(name)
        if not field or not field.value:
            continue
        if _parse_date(field.value) is None:
            issues.append(ValidationIssue("warning", f"Could not normalize date value '{field.value}'.", name))

    invoice_date = _parse_date(fields.get("invoice_date").value) if fields.get("invoice_date") else None
    due_date = _parse_date(fields.get("due_date").value) if fields.get("due_date") else None
    if invoice_date and due_date and due_date < invoice_date:
        issues.append(ValidationIssue("error", "Due date is earlier than invoice date.", "due_date"))


def _validate_amounts(fields: dict[str, FieldValue], line_items: list[dict], issues: list[ValidationIssue]) -> None:
    subtotal = _amount(fields.get("subtotal").value) if fields.get("subtotal") else None
    tax = _amount(fields.get("tax").value) if fields.get("tax") else 0.0
    discount = _amount(fields.get("discount").value) if fields.get("discount") else 0.0
    total = _amount(fields.get("total").value) if fields.get("total") else None

    if subtotal is not None and total is not None:
        expected = subtotal + (tax or 0.0) - (discount or 0.0)
        if abs(expected - total) > 0.05:
            issues.append(
                ValidationIssue(
                    "warning",
                    f"Subtotal + tax - discount = {expected:.2f}, but total is {total:.2f}.",
                    "total",
                )
            )

    item_total = sum(float(item.get("total") or 0) for item in line_items if _is_number(item.get("total")))
    if subtotal is not None and item_total and abs(item_total - subtotal) > 0.05:
        issues.append(
            ValidationIssue(
                "info",
                f"Line items sum to {item_total:.2f}; extracted subtotal is {subtotal:.2f}.",
                "subtotal",
            )
        )


def _parse_date(value: str | None) -> datetime | None:
    if not value:
        return None
    cleaned = value.strip()
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt)
        except ValueError:
            continue
    return None


def _amount(value: str | float | int | None) -> float | None:
    if value is None:
        return None
    cleaned = re.sub(r"[^0-9.\-]", "", str(value))
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _is_number(value: object) -> bool:
    try:
        float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return False
    return True
