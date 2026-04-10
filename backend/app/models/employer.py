from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Employer(Base):
    __tablename__ = "employers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    company_name: Mapped[str] = mapped_column(String(255), nullable=False)
    logo_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    website: Mapped[str | None] = mapped_column(String(500), nullable=True)
    industry_id: Mapped[int | None] = mapped_column(ForeignKey("industries.id"), nullable=True)
    company_size: Mapped[str | None] = mapped_column(
        String(50), nullable=True
    )  # e.g. "1-10", "11-50", "51-200", "201-500", "500+"
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    contact_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    contact_phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    district_id: Mapped[int | None] = mapped_column(ForeignKey("districts.id"), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="employer_profile")  # type: ignore[name-defined]  # noqa: F821
    industry: Mapped["Industry | None"] = relationship("Industry")  # type: ignore[name-defined]  # noqa: F821
    district: Mapped["District | None"] = relationship("District")  # type: ignore[name-defined]  # noqa: F821
    internships: Mapped[list["Internship"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Internship", back_populates="employer"
    )
