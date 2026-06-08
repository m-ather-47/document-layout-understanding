from __future__ import annotations

from PIL import Image, ImageFilter, ImageOps


def preprocess_image(
    image: Image.Image,
    *,
    autocontrast: bool = True,
    denoise: bool = False,
    deskew: bool = False,
) -> Image.Image:
    processed = image.convert("RGB")
    if autocontrast:
        processed = ImageOps.autocontrast(processed)
    if denoise:
        processed = processed.filter(ImageFilter.MedianFilter(size=3))
    if deskew:
        processed = _deskew_with_opencv(processed)
    return processed


def _deskew_with_opencv(image: Image.Image) -> Image.Image:
    try:
        import cv2
        import numpy as np
    except Exception:
        return image

    array = np.array(image)
    gray = cv2.cvtColor(array, cv2.COLOR_RGB2GRAY)
    gray = cv2.bitwise_not(gray)
    coords = np.column_stack(np.where(gray > 0))
    if coords.size == 0:
        return image
    angle = cv2.minAreaRect(coords)[-1]
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    if abs(angle) < 0.2 or abs(angle) > 10:
        return image
    height, width = array.shape[:2]
    center = (width // 2, height // 2)
    matrix = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(
        array,
        matrix,
        (width, height),
        flags=cv2.INTER_CUBIC,
        borderMode=cv2.BORDER_REPLICATE,
    )
    return Image.fromarray(rotated)

