from __future__ import annotations

import re


INVOICE_TERMS = {
    "invoice",
    "invoice no",
    "invoice number",
    "bill to",
    "ship to",
    "due date",
    "subtotal",
    "tax",
}
RECEIPT_TERMS = {"receipt", "cashier", "change", "paid", "sale", "store", "grand total"}
FORM_TERMS = {"registration", "application", "form", "name", "signature", "checkbox"}


def classify_document(text: str, hint: str | None = None) -> tuple[str, float]:
    if hint and hint != "unknown":
        return hint, 0.98

    normalized = re.sub(r"\s+", " ", text.lower())
    scores = {
        "invoice": _score_terms(normalized, INVOICE_TERMS),
        "receipt": _score_terms(normalized, RECEIPT_TERMS),
        "form": _score_terms(normalized, FORM_TERMS),
    }

    if re.search(r"\binv[-\s]?\d+", normalized):
        scores["invoice"] += 2
    if re.search(r"\b(total|amount)\b.{0,20}\d+[.,]\d{2}\b", normalized):
        scores["receipt"] += 1
    if normalized.count("?") >= 2 or normalized.count(":") >= 4:
        scores["form"] += 1

    label, score = max(scores.items(), key=lambda item: item[1])
    total = sum(scores.values())
    if score == 0:
        return "unknown", 0.35
    confidence = min(0.96, 0.45 + (score / max(total, 1)) * 0.5)
    return label, round(confidence, 2)


def _score_terms(text: str, terms: set[str]) -> int:
    return sum(1 for term in terms if term in text)

