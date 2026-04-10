from typing import Annotated

from fastapi import APIRouter, Depends

from app.core.deps import DBDep, require_role
from app.models.internship import InternshipStatus
from app.models.user import UserRole
from app.schemas.internship import InternshipListResponse, InternshipResponse, InternshipUpdate
from app.services import internship_service

router = APIRouter(prefix="/admin", tags=["admin"])

AdminDep = Annotated[object, Depends(require_role(UserRole.admin))]


@router.get("/internships", response_model=InternshipListResponse)
async def list_all_internships(
    db: DBDep,
    _: AdminDep,
    status: InternshipStatus | None = None,
    page: int = 1,
    page_size: int = 50,
) -> InternshipListResponse:
    effective_status = status or InternshipStatus.published
    return await internship_service.list_internships(
        db,
        status=effective_status,
        page=page,
        page_size=page_size,
    )


@router.patch("/internships/{internship_id}", response_model=InternshipResponse)
async def admin_update_internship(
    internship_id: int,
    data: InternshipUpdate,
    db: DBDep,
    current_admin: AdminDep,
) -> InternshipResponse:
    from app.models.user import User
    internship = await internship_service.update_internship(db, current_admin, internship_id, data)  # type: ignore[arg-type]
    return InternshipResponse.model_validate(internship)
