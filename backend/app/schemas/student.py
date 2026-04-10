from pydantic import BaseModel, Field


class StudentProfileUpdate(BaseModel):
    university_id: int | None = None
    major: str | None = None
    graduation_year: int | None = Field(None, ge=2000, le=2040)
    gpa: float | None = Field(None, ge=0.0, le=4.0)
    skills: list[str] | None = None
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    bio: str | None = None
    phone: str | None = None  # E.164


class StudentProfileResponse(BaseModel):
    id: int
    user_id: int
    university_id: int | None = None
    major: str | None = None
    graduation_year: int | None = None
    gpa: float | None = None
    cv_path: str | None = None
    skills: list[str] | None = None
    portfolio_url: str | None = None
    linkedin_url: str | None = None
    bio: str | None = None
    phone: str | None = None

    model_config = {"from_attributes": True}
