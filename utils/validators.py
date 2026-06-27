"""File upload validation utilities."""

from pathlib import Path

from utils.config import ALLOWED_EXTENSIONS, MAX_UPLOAD_SIZE_BYTES, MAX_UPLOAD_SIZE_MB


class ValidationError(Exception):
    pass


def validate_file_extension(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValidationError(
            f"Unsupported file type '{ext}'. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )
    return ext


def validate_file_size(file_bytes: bytes) -> None:
    size = len(file_bytes)
    if size == 0:
        raise ValidationError("Uploaded file is empty.")
    if size > MAX_UPLOAD_SIZE_BYTES:
        raise ValidationError(
            f"File exceeds maximum size of {MAX_UPLOAD_SIZE_MB} MB."
        )


def validate_upload(filename: str, file_bytes: bytes) -> str:
    ext = validate_file_extension(filename)
    validate_file_size(file_bytes)
    return ext
