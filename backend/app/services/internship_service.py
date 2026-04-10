import math
import re

from fastapi import HTTPException, status
from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.employer import Employer
from app.models.internship import Internship, InternshipCategory, InternshipStatus
from app.models.user import User
from app.schemas.internship import InternshipCreate, InternshipListResponse, InternshipResponse, InternshipUpdate


def _slugify(text: str, internship_id: int | None = None) -> str:
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[\s_-]+", "-", slug).strip("-")
    slug = slug[:260]
    if internship_id:
        slug = f"{slug}-{internship_id}"
    return slug


async def create_internship(db: AsyncSession, user: User, data: InternshipCreate) -> Internship:
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    if not employer:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "NO_EMPLOYER_PROFILE", "message": "Employer profile not found"},
        )

    internship = Internship(
        employer_id=employer.id,
        slug="placeholder",  # will update after flush
        **data.model_dump(exclude_none=True),
    )
    db.add(internship)
    await db.flush()
    internship.slug = _slugify(data.title, internship.id)
    await db.commit()
    await db.refresh(internship)
    return internship


async def get_internship_by_slug(db: AsyncSession, slug: str) -> Internship:
    result = await db.execute(
        select(Internship)
        .options(selectinload(Internship.employer))
        .where(Internship.slug == slug)
    )
    internship = result.scalar_one_or_none()
    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "INTERNSHIP_NOT_FOUND", "message": "Internship not found"},
        )
    return internship


async def update_internship(
    db: AsyncSession, user: User, internship_id: int, data: InternshipUpdate
) -> Internship:
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    internship = await db.scalar(select(Internship).where(Internship.id == internship_id))

    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "INTERNSHIP_NOT_FOUND", "message": "Internship not found"},
        )
    if not employer or internship.employer_id != employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Not your internship"},
        )

    update_data = data.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(internship, field, value)

    await db.commit()
    await db.refresh(internship)
    return internship


async def delete_internship(db: AsyncSession, user: User, internship_id: int) -> None:
    employer = await db.scalar(select(Employer).where(Employer.user_id == user.id))
    internship = await db.scalar(select(Internship).where(Internship.id == internship_id))

    if not internship:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "INTERNSHIP_NOT_FOUND", "message": "Internship not found"},
        )
    if not employer or internship.employer_id != employer.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"code": "FORBIDDEN", "message": "Not your internship"},
        )

    await db.delete(internship)
    await db.commit()


async def list_internships(
    db: AsyncSession,
    *,
    q: str | None = None,
    category: InternshipCategory | None = None,
    district_id: int | None = None,
    is_unpaid: bool | None = None,
    status: InternshipStatus = InternshipStatus.published,
    page: int = 1,
    page_size: int = 20,
) -> InternshipListResponse:
    query = (
        select(Internship)
        .options(selectinload(Internship.employer))
        .where(Internship.status == status)
    )

    if q:
        query = query.where(
            or_(
                Internship.search_vector.op("@@")(func.plainto_tsquery("english", q)),
                Internship.title.ilike(f"%{q}%"),
            )
        )
    if category:
        query = query.where(Internship.category == category)
    if district_id:
        query = query.where(Internship.district_id == district_id)
    if is_unpaid is not None:
        query = query.where(Internship.is_unpaid == is_unpaid)

    count_query = select(func.count()).select_from(query.subquery())
    total: int = await db.scalar(count_query) or 0

    query = query.order_by(Internship.created_at.desc())
    query = query.offset((page - 1) * page_size).limit(page_size)

    result = await db.execute(query)
    items = list(result.scalars().all())

    return InternshipListResponse(
        items=[InternshipResponse.model_validate(i) for i in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=max(1, math.ceil(total / page_size)),
    )
