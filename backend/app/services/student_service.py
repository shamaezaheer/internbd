import os
import uuid

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.student import StudentProfile
from app.models.user import User
from app.schemas.student import StudentProfileResponse, StudentProfileUpdate


async def get_student_profile(db: AsyncSession, user: User) -> StudentProfile:
    profile = await db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    if not profile:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "PROFILE_NOT_FOUND", "message": "Student profile not found"},
        )
    return profile


async def update_student_profile(
    db: AsyncSession, user: User, data: StudentProfileUpdate
) -> StudentProfileResponse:
    profile = await get_student_profile(db, user)

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(profile, field, value)

    await db.commit()
    await db.refresh(profile)
    return StudentProfileResponse.model_validate(profile)


async def upload_cv(db: AsyncSession, user: User, file: UploadFile) -> StudentProfileResponse:
    profile = await get_student_profile(db, user)

    max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content = await file.read()
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail={"code": "FILE_TOO_LARGE", "message": f"CV must be under {settings.MAX_UPLOAD_SIZE_MB}MB"},
        )

    allowed_types = {"application/pdf", "application/msword",
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
            detail={"code": "INVALID_FILE_TYPE", "message": "Only PDF and Word documents are accepted"},
        )

    upload_dir = os.path.join(settings.UPLOAD_DIR, "cv", str(user.id))
    os.makedirs(upload_dir, exist_ok=True)

    ext = os.path.splitext(file.filename or "cv.pdf")[1]
    filename = f"{uuid.uuid4()}{ext}"
    path = os.path.join(upload_dir, filename)

    with open(path, "wb") as f:
        f.write(content)

    # Delete old CV if exists
    if profile.cv_path and os.path.exists(profile.cv_path):
        os.remove(profile.cv_path)

    profile.cv_path = path
    await db.commit()
    await db.refresh(profile)
    return StudentProfileResponse.model_validate(profile)
