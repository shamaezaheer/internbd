import enum
from datetime import date, datetime

from sqlalchemy import (
    ARRAY,
    Boolean,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import TSVECTOR
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class InternshipStatus(str, enum.Enum):
    draft = "draft"
    published = "published"
    closed = "closed"
    expired = "expired"


class InternshipCategory(str, enum.Enum):
    engineering = "engineering"
    business = "business"
    it = "it"
    design = "design"
    research = "research"
    other = "other"


class Internship(Base):
    __tablename__ = "internships"
    __table_args__ = (
        Index("ix_internships_status_deadline_category", "status", "deadline", "category"),
        Index("ix_internships_search_vector", "search_vector", postgresql_using="gin"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(300), unique=True, nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    requirements: Mapped[str | None] = mapped_column(Text, nullable=True)
    responsibilities: Mapped[str | None] = mapped_column(Text, nullable=True)

    employer_id: Mapped[int] = mapped_column(
        ForeignKey("employers.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Location
    district_id: Mapped[int | None] = mapped_column(ForeignKey("districts.id"), nullable=True)
    location_label: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )  # free-text for "Remote" etc.

    # Duration
    duration_weeks: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_label: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )  # e.g. "3 months"

    # Stipend (BDT)
    is_unpaid: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    stipend_min: Mapped[int | None] = mapped_column(Numeric(10, 0), nullable=True)
    stipend_max: Mapped[int | None] = mapped_column(Numeric(10, 0), nullable=True)
    stipend_label: Mapped[str | None] = mapped_column(
        String(100), nullable=True
    )  # "Negotiable", "Based on performance", etc.

    # Classification
    category: Mapped[InternshipCategory] = mapped_column(
        Enum(InternshipCategory), nullable=False, default=InternshipCategory.other
    )
    discipline_tags: Mapped[list[str] | None] = mapped_column(ARRAY(String), nullable=True)

    # Lifecycle
    status: Mapped[InternshipStatus] = mapped_column(
        Enum(InternshipStatus), nullable=False, default=InternshipStatus.draft, index=True
    )
    deadline: Mapped[date | None] = mapped_column(Date, nullable=True)
    openings: Mapped[int | None] = mapped_column(Integer, nullable=True)

    # Full-text search
    search_vector: Mapped[str | None] = mapped_column(TSVECTOR, nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    # Relationships
    employer: Mapped["Employer"] = relationship("Employer", back_populates="internships")  # type: ignore[name-defined]  # noqa: F821
    district: Mapped["District | None"] = relationship("District")  # type: ignore[name-defined]  # noqa: F821
    applications: Mapped[list["Application"]] = relationship(  # type: ignore[name-defined]  # noqa: F821
        "Application", back_populates="internship"
    )
