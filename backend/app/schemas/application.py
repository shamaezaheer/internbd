from datetime import datetime

from pydantic import BaseModel

from app.models.application import ApplicationStatus
from app.schemas.internship import InternshipResponse


class ApplicationCreate(BaseModel):
    internship_id: int
    cover_letter: str | None = None


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


class StudentSummary(BaseModel):
    id: int
    user_id: int
    major: str | None = None
    graduation_year: int | None = None

    model_config = {"from_attributes": True}


class ApplicationResponse(BaseModel):
    id: int
    student_id: int
    internship_id: int
    status: ApplicationStatus
    cover_letter: str | None = None
    applied_at: datetime
    updated_at: datetime
    internship: InternshipResponse | None = None
    student: StudentSummary | None = None

    model_config = {"from_attributes": True}
