"""Shared request limits (abuse/DoS protection for an unauthenticated app)."""

from fastapi import HTTPException, UploadFile

MAX_PAGE_SIZE = 10_000
MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_REPORT_SPAN_DAYS = 366 * 20  # 20 years


async def read_upload(file: UploadFile, max_bytes: int = MAX_UPLOAD_BYTES) -> bytes:
    """Read an uploaded file, rejecting anything larger than max_bytes with 413."""
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413, detail=f"File too large (max {max_bytes // (1024 * 1024)} MB)"
        )
    return content
