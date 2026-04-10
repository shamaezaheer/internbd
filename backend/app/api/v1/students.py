from fastapi import APIRouter, UploadFile

from app.core.deps import CurrentUser, DBDep
from app.schemas.student import StudentProfileResponse, StudentProfileUpdate
from app.services import student_service

router = APIRouter(prefix="/students", tags=["students"])


@router.get("/me", response_model=StudentProfileResponse)
async def get_my_profile(db: DBDep, current_user: CurrentUser) -> StudentProfileResponse:
    profile = await student_service.get_student_profile(db, current_user)
    return StudentProfileResponse.model_validate(profile)


@router.patch("/me", response_model=StudentProfileResponse)
async def update_my_profile(
    data: StudentProfileUpdate,
    db: DBDep,
    current_user: CurrentUser,
) -> StudentProfileResponse:
    return await student_service.update_student_profile(db, current_user, data)


@router.post("/me/cv", response_model=StudentProfileResponse)
async def upload_cv(
    file: UploadFile,
    db: DBDep,
    current_user: CurrentUser,
) -> StudentProfileResponse:
    return await student_service.upload_cv(db, current_user, file)
