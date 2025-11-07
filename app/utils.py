"""Utility functions for image validation and processing"""

import io
import hashlib
import uuid
from typing import Tuple
from PIL import Image
from fastapi import UploadFile, HTTPException
from app.config import settings


def validate_image_file(file: UploadFile) -> None:
    """
    Validate uploaded image file

    Args:
        file: Uploaded file

    Raises:
        HTTPException: If validation fails
    """
    # Check file extension
    if not file.filename:
        raise HTTPException(status_code=400, detail="Filename is required")

    file_ext = file.filename.split(".")[-1].lower()
    if file_ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file extension. Allowed: {', '.join(settings.allowed_extensions_list)}"
        )

    # Check file size
    if file.size and file.size > settings.max_upload_size_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Max size: {settings.max_upload_size_mb}MB"
        )


async def read_and_validate_image(file: UploadFile) -> Tuple[bytes, Image.Image]:
    """
    Read and validate image file

    Args:
        file: Uploaded file

    Returns:
        Tuple of (image_bytes, PIL Image object)

    Raises:
        HTTPException: If image is invalid
    """
    validate_image_file(file)

    # Read file content
    try:
        image_bytes = await file.read()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read file: {str(e)}")

    # Validate it's a real image
    try:
        image = Image.open(io.BytesIO(image_bytes))
        image.verify()  # Verify it's a valid image

        # Re-open after verify (verify closes the image)
        image = Image.open(io.BytesIO(image_bytes))

        # Convert RGBA to RGB if needed
        if image.mode == "RGBA":
            rgb_image = Image.new("RGB", image.size, (255, 255, 255))
            rgb_image.paste(image, mask=image.split()[3])  # Use alpha channel as mask
            image = rgb_image
        elif image.mode not in ("RGB", "L"):
            image = image.convert("RGB")

        return image_bytes, image

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")


def generate_analysis_id() -> str:
    """Generate unique analysis ID"""
    return str(uuid.uuid4().hex)[:16]


def compute_image_hash(image_bytes: bytes) -> str:
    """
    Compute SHA256 hash of image

    Args:
        image_bytes: Image bytes

    Returns:
        SHA256 hash string
    """
    return hashlib.sha256(image_bytes).hexdigest()


def image_to_bytes(image: Image.Image, format: str = "JPEG") -> bytes:
    """
    Convert PIL Image to bytes

    Args:
        image: PIL Image
        format: Output format

    Returns:
        Image bytes
    """
    buffer = io.BytesIO()
    image.save(buffer, format=format)
    return buffer.getvalue()
