from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image

from .config import DATASET_DIR
from .models import FieldValue, LayoutElement, OCRToken


@dataclass(frozen=True)
class DatasetSample:
    dataset: str
    sample_id: str
    image_path: Path
    annotation_path: Path
    document_type: str


def dataset_status() -> dict[str, Any]:
    funsd_samples = discover_funsd_samples()
    demo_samples = discover_demo_samples()
    return {
        "dataset_dir": str(DATASET_DIR),
        "funsd_samples": len(funsd_samples),
        "demo_samples": len(demo_samples),
        "total_samples": len(funsd_samples) + len(demo_samples),
        "funsd_ready": bool(funsd_samples),
    }


def discover_samples() -> list[DatasetSample]:
    return discover_demo_samples() + discover_funsd_samples()


def discover_demo_samples(root: Path | None = None) -> list[DatasetSample]:
    root = root or DATASET_DIR / "demo_business_docs"
    if not root.exists():
        return []
    samples: list[DatasetSample] = []
    for annotation_path in sorted(root.glob("*.json")):
        try:
            payload = json.loads(annotation_path.read_text(encoding="utf-8"))
        except Exception:
            continue
        image_path = annotation_path.with_suffix(".png")
        if not image_path.exists():
            continue
        samples.append(
            DatasetSample(
                dataset="demo",
                sample_id=annotation_path.stem,
                image_path=image_path,
                annotation_path=annotation_path,
                document_type=payload.get("document_type", "unknown"),
            )
        )
    return samples


def discover_funsd_samples(root: Path | None = None) -> list[DatasetSample]:
    root = root or DATASET_DIR / "funsd"
    if not root.exists():
        return []
    samples: list[DatasetSample] = []
    for annotation_path in sorted(root.rglob("annotations/*.json")):
        if "__MACOSX" in annotation_path.parts:
            continue
        image_dir = annotation_path.parent.parent / "images"
        image_path = image_dir / f"{annotation_path.stem}.png"
        if not image_path.exists():
            image_path = image_dir / f"{annotation_path.stem}.jpg"
        if not image_path.exists():
            continue
        split = annotation_path.parent.parent.name
        samples.append(
            DatasetSample(
                dataset=f"funsd/{split}",
                sample_id=annotation_path.stem,
                image_path=image_path,
                annotation_path=annotation_path,
                document_type="form",
            )
        )
    return samples


def load_sample_payload(sample: DatasetSample) -> dict[str, Any]:
    if sample.dataset.startswith("funsd"):
        return load_funsd_annotation(sample.annotation_path)
    return load_demo_annotation(sample.annotation_path)


def load_sample_image(sample: DatasetSample) -> Image.Image:
    return Image.open(sample.image_path).convert("RGB")


def load_demo_annotation(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    tokens = [
        OCRToken(
            text=item["text"],
            bbox=[int(v) for v in item["bbox"]],
            confidence=float(item.get("confidence", 1.0)),
            label=item.get("label"),
        )
        for item in payload.get("tokens", [])
    ]
    fields = {
        key: FieldValue(name=key, value=str(value), confidence=1.0, source="demo annotation")
        for key, value in payload.get("fields", {}).items()
    }
    return {
        "document_type": payload.get("document_type", "unknown"),
        "tokens": tokens,
        "semantic_layout": [
            LayoutElement(
                label=item.get("label", "text"),
                bbox=[int(v) for v in item["bbox"]],
                confidence=float(item.get("confidence", 1.0)),
                source="demo annotation",
            )
            for item in payload.get("layout", [])
        ],
        "fields": fields,
        "line_items": payload.get("line_items", []),
        "key_value_pairs": payload.get("key_value_pairs", []),
    }


def load_funsd_annotation(path: Path) -> dict[str, Any]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    form = payload.get("form", [])
    tokens: list[OCRToken] = []
    semantic_layout: list[LayoutElement] = []
    entities_by_id: dict[int, dict[str, Any]] = {}

    for entity in form:
        entity_id = int(entity.get("id", -1))
        entities_by_id[entity_id] = entity
        label = entity.get("label", "other")
        box = _to_bbox(entity.get("box", [0, 0, 0, 0]))
        if entity.get("text"):
            semantic_layout.append(
                LayoutElement(
                    label=_map_funsd_label(label),
                    bbox=box,
                    confidence=1.0,
                    source="FUNSD annotation",
                )
            )
        for word in entity.get("words", []):
            text = str(word.get("text", "")).strip()
            if not text:
                continue
            tokens.append(
                OCRToken(
                    text=text,
                    bbox=_to_bbox(word.get("box", box)),
                    confidence=1.0,
                    label=label,
                )
            )

    pairs = _funsd_pairs(form, entities_by_id)
    fields = {
        _normalize_field_name(pair["key"]): FieldValue(
            name=_normalize_field_name(pair["key"]),
            value=pair["value"],
            confidence=1.0,
            source="FUNSD linking",
            bbox=pair.get("value_bbox"),
        )
        for pair in pairs
        if pair.get("key") and pair.get("value")
    }
    return {
        "document_type": "form",
        "tokens": tokens,
        "semantic_layout": semantic_layout,
        "fields": fields,
        "line_items": [],
        "key_value_pairs": pairs,
    }


def _funsd_pairs(form: list[dict[str, Any]], entities_by_id: dict[int, dict[str, Any]]) -> list[dict[str, Any]]:
    seen: set[tuple[int, int]] = set()
    pairs: list[dict[str, Any]] = []
    for entity in form:
        source_id = int(entity.get("id", -1))
        for left, right in entity.get("linking", []):
            link = (int(left), int(right))
            if link in seen:
                continue
            seen.add(link)
            first = entities_by_id.get(link[0])
            second = entities_by_id.get(link[1])
            if not first or not second:
                continue
            question, answer = _orient_funsd_pair(first, second)
            if question and answer:
                pairs.append(
                    {
                        "key": str(question.get("text", "")).strip(),
                        "value": str(answer.get("text", "")).strip(),
                        "key_bbox": _to_bbox(question.get("box", [0, 0, 0, 0])),
                        "value_bbox": _to_bbox(answer.get("box", [0, 0, 0, 0])),
                    }
                )
    return pairs


def _orient_funsd_pair(first: dict[str, Any], second: dict[str, Any]) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    first_label = first.get("label")
    second_label = second.get("label")
    if first_label == "question" and second_label == "answer":
        return first, second
    if first_label == "answer" and second_label == "question":
        return second, first
    return None, None


def _map_funsd_label(label: str) -> str:
    return {
        "header": "header",
        "question": "form field",
        "answer": "key-value pair",
        "other": "paragraph",
    }.get(label, label)


def _normalize_field_name(value: str) -> str:
    cleaned = "".join(char.lower() if char.isalnum() else "_" for char in value.strip())
    while "__" in cleaned:
        cleaned = cleaned.replace("__", "_")
    return cleaned.strip("_") or "field"


def _to_bbox(values: Any) -> list[int]:
    if not isinstance(values, list) or len(values) != 4:
        return [0, 0, 0, 0]
    return [int(float(value)) for value in values]
