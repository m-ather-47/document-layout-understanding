from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


BBox = list[int]


@dataclass
class OCRToken:
    text: str
    bbox: BBox
    confidence: float = 1.0
    label: str | None = None


@dataclass
class LayoutElement:
    label: str
    bbox: BBox
    confidence: float = 1.0
    source: str = "heuristic"


@dataclass
class FieldValue:
    name: str
    value: str
    confidence: float = 0.7
    source: str = "heuristic"
    bbox: BBox | None = None


@dataclass
class ValidationIssue:
    level: str
    message: str
    field: str | None = None


@dataclass
class DocumentResult:
    document_id: str
    file_name: str
    document_type: str
    classification_confidence: float
    page_count: int
    text: str
    ocr_tokens: list[OCRToken] = field(default_factory=list)
    layout_elements: list[LayoutElement] = field(default_factory=list)
    fields: dict[str, FieldValue] = field(default_factory=dict)
    line_items: list[dict[str, Any]] = field(default_factory=list)
    validation: list[ValidationIssue] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

