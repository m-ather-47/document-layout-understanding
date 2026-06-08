from __future__ import annotations

import csv
import io
import json
from typing import Any

from .models import DocumentResult


def result_to_json_bytes(result: DocumentResult) -> bytes:
    return json.dumps(result.to_dict(), indent=2, ensure_ascii=False).encode("utf-8")


def fields_to_csv_bytes(result: DocumentResult) -> bytes:
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=["field", "value", "confidence", "source"])
    writer.writeheader()
    for field in result.fields.values():
        writer.writerow(
            {
                "field": field.name,
                "value": field.value,
                "confidence": field.confidence,
                "source": field.source,
            }
        )
    return stream.getvalue().encode("utf-8")


def line_items_to_csv_bytes(result: DocumentResult) -> bytes:
    stream = io.StringIO()
    rows = result.line_items or []
    fieldnames = _fieldnames(rows) or ["description", "quantity", "unit_price", "total"]
    writer = csv.DictWriter(stream, fieldnames=fieldnames)
    writer.writeheader()
    for row in rows:
        writer.writerow({key: row.get(key, "") for key in fieldnames})
    return stream.getvalue().encode("utf-8")


def result_to_excel_bytes(result: DocumentResult) -> bytes:
    try:
        import pandas as pd
    except Exception as exc:  # pragma: no cover - dependency provided by requirements
        raise RuntimeError("Excel export requires pandas and openpyxl.") from exc

    stream = io.BytesIO()
    fields = [
        {
            "field": field.name,
            "value": field.value,
            "confidence": field.confidence,
            "source": field.source,
        }
        for field in result.fields.values()
    ]
    layout = [element.__dict__ for element in result.layout_elements]
    validation = [issue.__dict__ for issue in result.validation]
    with pd.ExcelWriter(stream, engine="openpyxl") as writer:
        pd.DataFrame(fields).to_excel(writer, sheet_name="fields", index=False)
        pd.DataFrame(result.line_items).to_excel(writer, sheet_name="line_items", index=False)
        pd.DataFrame(layout).to_excel(writer, sheet_name="layout", index=False)
        pd.DataFrame(validation).to_excel(writer, sheet_name="validation", index=False)
    stream.seek(0)
    return stream.read()


def _fieldnames(rows: list[dict[str, Any]]) -> list[str]:
    names: list[str] = []
    for row in rows:
        for key in row:
            if key not in names:
                names.append(key)
    return names

