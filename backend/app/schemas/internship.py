from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.models.internship import InternshipCategory, InternshipStatus


class InternshipCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=20)
    requirements: str | None = None
    responsibilities: str | None = None
    district_id: int | None = None
    location_label: str | None = None
    duration_weeks: int | None = None
    duration_label: str | None = None
    is_unpaid: bool = False
    stipend_min: Decimal | None = None
    stipend_max: Decimal | None = None
    stipend_label: str | None = None
    category: InternshipCategory = InternshipCategory.other
    discipline_tags: list[str] | None = None
    deadline: date | None = None
    openings: int | None = None


class InternshipUpdate(BaseModel):
    title: str | None = Field(None, min_length=3, max_length=255)
    description: str | None = None
    requirements: str | None = None
    responsibilities: str | None = None
    district_id: int | None = None
    location_label: str | None = None
    duration_weeks: int | None = None
    duration_label: str | None = None
    is_unpaid: bool | None = None
    stipend_min: Decimal | None = None
    stipend_max: Decimal | None = None
    stipend_label: str | None = None
    category: InternshipCategory | None = None
    discipline_tags: list[str] | None = None
    status: InternshipStatus | None = None
    deadline: date | None = None
    openings: int | None = None


class EmployerSummary(BaseModel):
    id: int
    company_name: str
    logo_path: str | None = None
    is_verified: bool

    model_config = {"from_attributes": True}


class InternshipResponse(BaseModel):
    id: int
    title: str
    slug: str
    description: str
    requirements: str | None = None
    responsibilities: str | None = None
    employer: EmployerSummary
    location_label: str | None = None
    duration_label: str | None = None
    is_unpaid: bool
    stipend_min: Decimal | None = None
    stipend_max: Decimal | None = None
    stipend_label: str | None = None
    category: InternshipCategory
    discipline_tags: list[str] | None = None
    status: InternshipStatus
    deadline: date | None = None
    openings: int | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class InternshipListResponse(BaseModel):
    items: list[InternshipResponse]
    total: int
    page: int
    page_size: int
    pages: int
