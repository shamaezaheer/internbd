from fastapi import APIRouter

from app.core.deps import CurrentUser, DBDep
from app.schemas.employer import EmployerProfileUpdate, EmployerResponse
from app.services import employer_service

router = APIRouter(prefix="/employers", tags=["employers"])


@router.get("/me", response_model=EmployerResponse)
async def get_my_profile(db: DBDep, current_user: CurrentUser) -> EmployerResponse:
    return await employer_service.get_my_employer_profile(db, current_user)


@router.patch("/me", response_model=EmployerResponse)
async def update_my_profile(
    data: EmployerProfileUpdate,
    db: DBDep,
    current_user: CurrentUser,
) -> EmployerResponse:
    return await employer_service.update_employer_profile(db, current_user, data)


@router.get("/{employer_id}", response_model=EmployerResponse)
async def get_employer(employer_id: int, db: DBDep) -> EmployerResponse:
    return await employer_service.get_employer_profile(db, employer_id)
