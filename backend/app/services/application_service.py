from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.application import Application, ApplicationStatus
from app.models.employer import Employer
from app.models.internship import Internship, InternshipStatus
from app.models.student import StudentProfile
from app.models.user import User, UserRole
from app.schemas.application import ApplicationCreate, ApplicationResponse


async def submit_application(
    db: AsyncSession, user: User, data: ApplicationCreate
) -> Application:
    if user.role != UserRole.student:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only students can apply"},
        )

    student = await db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    if not student:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"code": "NO_STUDENT_PROFILE", "message": "Complete your profile first"},
        )

    internship = await db.scalar(
        select(Internship).where(Internship.id == data.internship_id)
    )
    if not internship or internship.status != InternshipStatus.published:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "INTERNSHIP_NOT_FOUND", "message": "Internship not found or not open"},
        )

    existing = await db.scalar(
        select(Application).where(
            Application.student_id == student.id,
            Application.internship_id == data.internship_id,
        )
    )
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={"code": "ALREADY_APPLIED", "message": "Already applied to this internship"},
        )

    application = Application(
        student_id=student.id,
        internship_id=data.internship_id,
        cover_letter=data.cover_letter,
        status=ApplicationStatus.submitted,
    )
    db.add(application)
    await db.commit()
    await db.refresh(application)
    return application


async def get_student_applications(
    db: AsyncSession, user: User
) -> list[ApplicationResponse]:
    student = await db.scalar(select(StudentProfile).where(StudentProfile.user_id == user.id))
    if not student:
        return []

    result = await db.execute(
        select(Application)
        .options(selectinload(Application.internship).selectinload(Internship.employer))
        .where(Application.student_id == student.id)
        .order_by(Application.applied_at.desc())
    )
    applications = list(result.scalars().all())
    return [ApplicationResponse.model_validate(a) for a in applications]


async def update_application_status(
    db: AsyncSession, user: User, application_id: int, new_status: ApplicationStatus
) -> Application:
    # Only employers can update application status
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Only employers can update application status"},
        )

    result = await db.execute(
        select(Application)
        .options(selectinload(Application.internship))
        .where(Application.id == application_id)
    )
    application = result.scalar_one_or_none()

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "APPLICATION_NOT_FOUND", "message": "Application not found"},
        )
    if application.internship.employer_id != employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Not your internship"},
        )

    application.status = new_status
    await db.commit()
    await db.refresh(application)
    return application


async def get_internship_applicants(
    db: AsyncSession, user: User, internship_id: int
) -> list[ApplicationResponse]:
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Employer access required"},
        )

    internship = await db.scalar(
        select(Internship).where(
            Internship.id == internship_id, Internship.employer_id == employer.id
        )
    )
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "INTERNSHIP_NOT_FOUND", "message": "Internship not found"},
        )

    result = await db.execute(
        select(Application)
        .options(selectinload(Application.student))
        .where(Application.internship_id == internship_id)
        .order_by(Application.applied_at.desc())
    )
    applications = list(result.scalars().all())
    return [ApplicationResponse.model_validate(a) for a in applications]
