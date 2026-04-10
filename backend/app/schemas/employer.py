from pydantic import BaseModel


class EmployerProfileUpdate(BaseModel):
    company_name: str | None = None
    website: str | None = None
    industry_id: int | None = None
    company_size: str | None = None
    description: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    district_id: int | None = None


class EmployerResponse(BaseModel):
    id: int
    user_id: int
    company_name: str
    logo_path: str | None = None
    website: str | None = None
    industry_id: int | None = None
    company_size: str | None = None
    description: str | None = None
    contact_email: str | None = None
    contact_phone: str | None = None
    is_verified: bool
    district_id: int | None = None

    model_config = {"from_attributes": True}
