from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.core.deps import CurrentUser, DBDep, require_role
from app.models.internship import InternshipCategory, InternshipStatus
from app.models.user import UserRole
from app.schemas.internship import (
    InternshipCreate,
    InternshipListResponse,
    InternshipResponse,
    InternshipUpdate,
)
from app.services import internship_service

router = APIRouter(prefix="/internships", tags=["internships"])


@router.get("", response_model=InternshipListResponse)
async def list_internships(
    db: DBDep,
    q: Annotated[str | None, Query(description="Full-text search")] = None,
    category: InternshipCategory | None = None,
    district_id: int | None = None,
    is_unpaid: bool | None = None,
    page: Annotated[int, Query(ge=1)] = 1,
    page_size: Annotated[int, Query(ge=1, le=100)] = 20,
) -> InternshipListResponse:
    return await internship_service.list_internships(
        db,
        q=q,
        category=category,
        district_id=district_id,
        is_unpaid=is_unpaid,
        status=InternshipStatus.published,
        page=page,
        page_size=page_size,
    )


@router.post("", response_model=InternshipResponse, status_code=201)
async def create_internship(
    data: InternshipCreate,
    db: DBDep,
    current_user: Annotated[
        object, Depends(require_role(UserRole.employer, UserRole.admin))
    ],
) -> InternshipResponse:
    from app.models.user import User
    internship = await internship_service.create_internship(db, current_user, data)  # type: ignore[arg-type]
    return InternshipResponse.model_validate(internship)


@router.get("/{slug}", response_model=InternshipResponse)
async def get_internship(slug: str, db: DBDep) -> InternshipResponse:
    internship = await internship_service.get_internship_by_slug(db, slug)
    return InternshipResponse.model_validate(internship)


@router.patch("/{internship_id}", response_model=InternshipResponse)
async def update_internship(
    internship_id: int,
    data: InternshipUpdate,
    db: DBDep,
    current_user: Annotated[
        object, Depends(require_role(UserRole.employer, UserRole.admin))
    ],
) -> InternshipResponse:
    internship = await internship_service.update_internship(db, current_user, internship_id, data)  # type: ignore[arg-type]
    return InternshipResponse.model_validate(internship)


@router.delete("/{internship_id}", status_code=204)
async def delete_internship(
    internship_id: int,
    db: DBDep,
    current_user: Annotated[
        object, Depends(require_role(UserRole.employer, UserRole.admin))
    ],
) -> None:
    await internship_service.delete_internship(db, current_user, internship_id)  # type: ignore[arg-type]
