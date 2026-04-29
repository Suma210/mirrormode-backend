from __future__ import annotations

from fastapi import HTTPException, UploadFile

from app.config import settings

try:
    import cloudinary  # type: ignore
    import cloudinary.uploader  # type: ignore
except Exception:  # pragma: no cover
    cloudinary = None


ALLOWED_VIDEO_TYPES = {"video/mp4", "video/webm", "video/quicktime"}
MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB


def _ensure_cloudinary_configured() -> None:
    if cloudinary is None:
        raise HTTPException(status_code=500, detail="Cloudinary is not installed")
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True,
    )


async def validate_video(file: UploadFile) -> None:
    """Validate video MIME type."""
    if file.content_type not in ALLOWED_VIDEO_TYPES:
        raise HTTPException(status_code=400, detail="Unsupported video type")


async def upload_video_to_cloudinary(file: UploadFile) -> str:
    """Upload the video to Cloudinary and return the secure URL."""
    _ensure_cloudinary_configured()
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large (max 100MB)")
    try:
        result = cloudinary.uploader.upload(
            content,
            resource_type="video",
            folder="mirrormode/interviews",
        )
        secure_url = result.get("secure_url")
        if not secure_url:
            raise HTTPException(status_code=500, detail="Upload failed")
        return secure_url
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="Cloudinary upload failed")


def delete_video_from_cloudinary(public_id: str) -> None:
    """Delete a video from Cloudinary by public_id."""
    _ensure_cloudinary_configured()
    try:
        cloudinary.uploader.destroy(public_id, resource_type="video")
    except Exception:
        raise HTTPException(status_code=500, detail="Cloudinary delete failed")
