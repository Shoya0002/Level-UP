"""Uploaded avatars: validated and re-encoded on the server, then stored in the database (a few KB each)."""

import base64
import binascii
import io
import re

from fastapi import HTTPException
from PIL import Image, ImageOps, UnidentifiedImageError

MAX_BYTES = 5 * 1024 * 1024
# base64 grows the file by a third; anything longer than this can not hold a 5 MB image
MAX_TEXT = (MAX_BYTES * 4) // 3 + 1024
MAX_PIXELS = 40_000_000
SIZE = 256
_DATA_URL = re.compile(r"^data:image/(png|jpe?g|webp|gif);base64,", re.IGNORECASE)


def process_avatar(data_url: str) -> bytes:
    """A data URL from the browser's cropper -> a 256x256 WebP. 413 when it is over 5 MB, 422 when it is not a
    usable image."""
    if len(data_url) > MAX_TEXT:
        raise HTTPException(413, "Image is larger than 5 MB")
    m = _DATA_URL.match(data_url)
    if not m:
        raise HTTPException(422, "Upload a PNG, JPEG, WebP or GIF image")
    try:
        raw = base64.b64decode(data_url[m.end() :], validate=True)
    except (binascii.Error, ValueError):
        raise HTTPException(422, "The image could not be read") from None
    if len(raw) > MAX_BYTES:
        raise HTTPException(413, "Image is larger than 5 MB")
    try:
        img = Image.open(io.BytesIO(raw))
        if img.width * img.height > MAX_PIXELS:
            raise HTTPException(422, "Image is too large")
        img = ImageOps.exif_transpose(img)
        img = ImageOps.fit(img.convert("RGBA"), (SIZE, SIZE), Image.Resampling.LANCZOS)
    except HTTPException:
        raise
    except (UnidentifiedImageError, OSError, ValueError, Image.DecompressionBombError):
        raise HTTPException(422, "The image could not be read") from None
    out = io.BytesIO()
    img.save(out, format="WEBP", quality=85)
    return out.getvalue()
