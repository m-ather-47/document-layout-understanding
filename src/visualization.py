from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

from .models import LayoutElement, OCRToken


PALETTE = {
    "header": "#1f77b4",
    "footer": "#6c757d",
    "title": "#9467bd",
    "paragraph": "#17a2b8",
    "table": "#ff7f0e",
    "line-item table": "#ff7f0e",
    "form field": "#2ca02c",
    "key-value pair": "#d62728",
    "checkbox": "#8c564b",
}


def draw_layout(image: Image.Image, elements: list[LayoutElement]) -> Image.Image:
    rendered = image.convert("RGB").copy()
    draw = ImageDraw.Draw(rendered, "RGBA")
    font = _font()
    for element in elements:
        color = PALETTE.get(element.label, "#111827")
        draw.rectangle(element.bbox, outline=_hex_to_rgba(color, 230), width=3)
        _draw_label(draw, element.bbox, element.label, color, font)
    return rendered


def draw_ocr(image: Image.Image, tokens: list[OCRToken]) -> Image.Image:
    rendered = image.convert("RGB").copy()
    draw = ImageDraw.Draw(rendered, "RGBA")
    font = _font()
    for token in tokens:
        color = "#2563eb"
        draw.rectangle(token.bbox, outline=_hex_to_rgba(color, 210), width=2)
        if token.confidence < 0.6:
            _draw_label(draw, token.bbox, f"{token.confidence:.2f}", "#b91c1c", font)
    return rendered


def _draw_label(draw: ImageDraw.ImageDraw, bbox: list[int], label: str, color: str, font: ImageFont.ImageFont) -> None:
    x1, y1, _, _ = bbox
    text_bbox = draw.textbbox((x1, y1), label, font=font)
    width = text_bbox[2] - text_bbox[0] + 8
    height = text_bbox[3] - text_bbox[1] + 6
    y = max(0, y1 - height)
    draw.rectangle([x1, y, x1 + width, y + height], fill=_hex_to_rgba(color, 220))
    draw.text((x1 + 4, y + 2), label, fill=(255, 255, 255, 255), font=font)


def _font() -> ImageFont.ImageFont:
    try:
        return ImageFont.truetype("DejaVuSans.ttf", 14)
    except Exception:
        return ImageFont.load_default()


def _hex_to_rgba(value: str, alpha: int) -> tuple[int, int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[idx : idx + 2], 16) for idx in (0, 2, 4)) + (alpha,)

