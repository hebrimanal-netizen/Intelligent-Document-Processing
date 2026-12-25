"""Prepare an image for OCR. The source file is never overwritten."""

from __future__ import annotations

from dataclasses import dataclass

import cv2
import numpy as np
from PIL import Image, ImageOps

from ai_engine.config import settings


@dataclass(frozen=True)
class ProcessedImage:
    image_rgb: np.ndarray
    width: int
    height: int
    skew_angle: float


def load_image(path: str) -> Image.Image:
    with Image.open(path) as image:
        transposed = ImageOps.exif_transpose(image)
        return _to_rgb(transposed)


def _to_rgb(image: Image.Image) -> Image.Image:
    if image.mode == "RGB":
        return image.copy()
    if image.mode == "RGBA":
        background = Image.new("RGB", image.size, (255, 255, 255))
        background.paste(image, mask=image.getchannel("A"))
        return background
    return image.convert("RGB")


def process_pil_image(image: Image.Image) -> ProcessedImage:
    """Resize only. Median blur, CLAHE and deskew are not applied.

    On 2026-12-24, those steps raised EasyOCR CER on a FUNSD training scan
    from 0.517 to 0.804 and on a CUAD contract page from 0.541 to 0.789.
    The invoice fixture stayed at CER 0.0 either way. FUNSD testing_data
    was not used to choose this setting.
    """
    rgb = np.asarray(_to_rgb(image), dtype=np.uint8)
    rgb = _resize(rgb, settings.max_image_side)
    height, width = rgb.shape[:2]
    return ProcessedImage(image_rgb=rgb, width=width, height=height, skew_angle=0.0)


def _resize(image: np.ndarray, max_side: int) -> np.ndarray:
    height, width = image.shape[:2]
    longest = max(height, width)
    if longest <= max_side:
        return image
    scale = max_side / float(longest)
    new_size = (max(1, int(round(width * scale))), max(1, int(round(height * scale))))
    return cv2.resize(image, new_size, interpolation=cv2.INTER_AREA)


def _reduce_noise(image: np.ndarray) -> np.ndarray:
    height, width = image.shape[:2]
    if min(height, width) < 32:
        return image
    return cv2.medianBlur(image, 3)


def _enhance_contrast(image: np.ndarray) -> np.ndarray:
    lab = cv2.cvtColor(image, cv2.COLOR_RGB2LAB)
    lightness, green_red, blue_yellow = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=1.5, tileGridSize=(8, 8))
    merged = cv2.merge((clahe.apply(lightness), green_red, blue_yellow))
    return cv2.cvtColor(merged, cv2.COLOR_LAB2RGB)


def _deskew(image: np.ndarray) -> tuple[np.ndarray, float]:
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    _threshold, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    coords = cv2.findNonZero(binary)
    if coords is None or len(coords) < 100:
        return image, 0.0
    angle = float(cv2.minAreaRect(coords)[-1])
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    if abs(angle) < 0.8 or abs(angle) > 10:
        return image, 0.0
    height, width = image.shape[:2]
    matrix = cv2.getRotationMatrix2D((width / 2, height / 2), angle, 1.0)
    rotated = cv2.warpAffine(
        image,
        matrix,
        (width, height),
        flags=cv2.INTER_LINEAR,
        borderMode=cv2.BORDER_CONSTANT,
        borderValue=(255, 255, 255),
    )
    return rotated, angle
