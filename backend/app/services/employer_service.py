from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.employer import Employer
from app.models.user import User
from app.schemas.employer import EmployerProfileUpdate, EmployerResponse


async def get_employer_profile(db: AsyncSession, employer_id: int) -> EmployerResponse:
    employer = await db.scalar(select(Employer).where(Employer.id == employer_id))
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "EMPLOYER_NOT_FOUND", "message": "Employer not found"},
        )
    return EmployerResponse.model_validate(employer)


async def get_my_employer_profile(db: AsyncSession, user: User) -> EmployerResponse:
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "EMPLOYER_NOT_FOUND", "message": "Employer profile not found"},
        )
    return EmployerResponse.model_validate(employer)


async def update_employer_profile(
    db: AsyncSession, user: User, data: EmployerProfileUpdate
) -> EmployerResponse:
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "EMPLOYER_NOT_FOUND", "message": "Employer profile not found"},
        )

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(employer, field, value)

    await db.commit()
    await db.refresh(employer)
    return EmployerResponse.model_validate(employer)
