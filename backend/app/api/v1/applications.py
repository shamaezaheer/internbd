from fastapi import APIRouter

from app.core.deps import CurrentUser, DBDep
from app.models.application import ApplicationStatus
from app.schemas.application import ApplicationCreate, ApplicationResponse, ApplicationStatusUpdate
from app.services import application_service

router = APIRouter(prefix="/applications", tags=["applications"])


@router.post("", response_model=ApplicationResponse, status_code=201)
async def submit_application(
    data: ApplicationCreate,
    db: DBDep,
    current_user: CurrentUser,
) -> ApplicationResponse:
    application = await application_service.submit_application(db, current_user, data)
    return ApplicationResponse.model_validate(application)


@router.get("/mine", response_model=list[ApplicationResponse])
async def my_applications(
    db: DBDep,
    current_user: CurrentUser,
) -> list[ApplicationResponse]:
    return await application_service.get_student_applications(db, current_user)


@router.patch("/{application_id}/status", response_model=ApplicationResponse)
async def update_status(
    application_id: int,
    data: ApplicationStatusUpdate,
    db: DBDep,
    current_user: CurrentUser,
) -> ApplicationResponse:
    application = await application_service.update_application_status(
        db, current_user, application_id, data.status
    )
    return ApplicationResponse.model_validate(application)


@router.get("/internship/{internship_id}", response_model=list[ApplicationResponse])
async def internship_applicants(
    internship_id: int,
    db: DBDep,
    current_user: CurrentUser,
) -> list[ApplicationResponse]:
    return await application_service.get_internship_applicants(db, current_user, internship_id)
