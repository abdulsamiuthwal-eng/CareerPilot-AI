"""
File validation service.
Validates file types, sizes, and integrity before processing.
"""

from typing import Tuple, Optional
from pathlib import Path


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}
SUPPORTED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "text/plain",
}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


class FileValidationError(Exception):
    def __init__(self, detail: str, error_code: Optional[str] = None):
        self.detail = detail
        self.error_code = error_code
        super().__init__(detail)


def validate_file_extension(filename: str) -> bool:
    ext = Path(filename).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise FileValidationError(
            f"Unsupported file format '{ext}'. Supported formats: PDF, DOCX, TXT",
            error_code="UNSUPPORTED_FORMAT",
        )
    return True


def validate_mime_type(mime_type: str) -> bool:
    if mime_type not in SUPPORTED_MIME_TYPES:
        raise FileValidationError(
            f"Unsupported file type '{mime_type}'",
            error_code="UNSUPPORTED_MIME_TYPE",
        )
    return True


def validate_file_size(file_size: int) -> bool:
    if file_size <= 0:
        raise FileValidationError("File appears to be empty", error_code="EMPTY_FILE")
    if file_size > MAX_FILE_SIZE:
        raise FileValidationError(
            f"File size exceeds maximum limit of 20 MB",
            error_code="FILE_TOO_LARGE",
        )
    return True


def validate_file_content(content: bytes, filename: str) -> Tuple[bool, str]:
    ext = Path(filename).suffix.lower()

    if len(content) == 0:
        raise FileValidationError("File is empty", error_code="EMPTY_FILE")

    if ext == ".pdf":
        if not content.startswith(b"%PDF"):
            raise FileValidationError("Invalid PDF file", error_code="INVALID_PDF")
        if b"/Encrypt" in content[:1024]:
            raise FileValidationError(
                "Password-protected PDFs are not supported",
                error_code="ENCRYPTED_FILE",
            )

    elif ext == ".docx":
        if not content.startswith(b"PK"):
            raise FileValidationError(
                "Invalid DOCX file (not a valid ZIP archive)",
                error_code="INVALID_DOCX",
            )

    return True, ""


def validate_file(
    content: bytes, filename: str, mime_type: str, file_size: int
) -> bool:
    validate_file_extension(filename)
    validate_mime_type(mime_type)
    validate_file_size(file_size)
    validate_file_content(content, filename)
    return True
