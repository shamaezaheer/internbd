"""Initial schema

Revision ID: 0001
Revises:
Create Date: 2026-04-10 00:00:00.000000

"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # --- Enums ---
    userrole = postgresql.ENUM("student", "employer", "admin", name="userrole", create_type=False)
    userrole.create(op.get_bind(), checkfirst=True)

    internshipstatus = postgresql.ENUM(
        "draft", "published", "closed", "expired",
        name="internshipstatus", create_type=False
    )
    internshipstatus.create(op.get_bind(), checkfirst=True)

    internshipcategory = postgresql.ENUM(
        "engineering", "business", "it", "design", "research", "other",
        name="internshipcategory", create_type=False
    )
    internshipcategory.create(op.get_bind(), checkfirst=True)

    applicationstatus = postgresql.ENUM(
        "submitted", "viewed", "shortlisted", "rejected", "accepted",
        name="applicationstatus", create_type=False
    )
    applicationstatus.create(op.get_bind(), checkfirst=True)

    # --- Reference tables ---
    op.create_table(
        "divisions",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name_en", sa.String(100), nullable=False),
        sa.Column("name_bn", sa.String(100), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name_en"),
    )
    op.create_table(
        "districts",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name_en", sa.String(100), nullable=False),
        sa.Column("name_bn", sa.String(100), nullable=True),
        sa.Column("division_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["division_id"], ["divisions.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name_en"),
    )
    op.create_table(
        "universities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("short_name", sa.String(20), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
        sa.UniqueConstraint("short_name"),
    )
    op.create_table(
        "industries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "disciplines",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(100), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )

    # --- Users ---
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("hashed_password", sa.String(255), nullable=True),
        sa.Column("role", sa.Enum("student", "employer", "admin", name="userrole"), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("google_id", sa.String(255), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)
    op.create_index("ix_users_google_id", "users", ["google_id"], unique=True)

    # --- Student profiles ---
    op.create_table(
        "student_profiles",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("university_id", sa.Integer(), nullable=True),
        sa.Column("major", sa.String(255), nullable=True),
        sa.Column("graduation_year", sa.Integer(), nullable=True),
        sa.Column("gpa", sa.Float(), nullable=True),
        sa.Column("cv_path", sa.String(500), nullable=True),
        sa.Column("skills", sa.ARRAY(sa.String()), nullable=True),
        sa.Column("portfolio_url", sa.String(500), nullable=True),
        sa.Column("linkedin_url", sa.String(500), nullable=True),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["university_id"], ["universities.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    # --- Employers ---
    op.create_table(
        "employers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("company_name", sa.String(255), nullable=False),
        sa.Column("logo_path", sa.String(500), nullable=True),
        sa.Column("website", sa.String(500), nullable=True),
        sa.Column("industry_id", sa.Integer(), nullable=True),
        sa.Column("company_size", sa.String(50), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("contact_email", sa.String(255), nullable=True),
        sa.Column("contact_phone", sa.String(20), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("district_id", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["industry_id"], ["industries.id"]),
        sa.ForeignKeyConstraint(["district_id"], ["districts.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id"),
    )

    # --- Internships ---
    op.create_table(
        "internships",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("slug", sa.String(300), nullable=False),
        sa.Column("description", sa.Text(), nullable=False),
        sa.Column("requirements", sa.Text(), nullable=True),
        sa.Column("responsibilities", sa.Text(), nullable=True),
        sa.Column("employer_id", sa.Integer(), nullable=False),
        sa.Column("district_id", sa.Integer(), nullable=True),
        sa.Column("location_label", sa.String(255), nullable=True),
        sa.Column("duration_weeks", sa.Integer(), nullable=True),
        sa.Column("duration_label", sa.String(100), nullable=True),
        sa.Column("is_unpaid", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("stipend_min", sa.Numeric(10, 0), nullable=True),
        sa.Column("stipend_max", sa.Numeric(10, 0), nullable=True),
        sa.Column("stipend_label", sa.String(100), nullable=True),
        sa.Column(
            "category",
            sa.Enum(
                "engineering", "business", "it", "design", "research", "other",
                name="internshipcategory",
            ),
            nullable=False,
            server_default="other",
        ),
        sa.Column("discipline_tags", sa.ARRAY(sa.String()), nullable=True),
        sa.Column(
            "status",
            sa.Enum("draft", "published", "closed", "expired", name="internshipstatus"),
            nullable=False,
            server_default="draft",
        ),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("openings", sa.Integer(), nullable=True),
        sa.Column("search_vector", postgresql.TSVECTOR(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["employer_id"], ["employers.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["district_id"], ["districts.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_internships_slug", "internships", ["slug"], unique=True)
    op.create_index("ix_internships_employer_id", "internships", ["employer_id"])
    op.create_index("ix_internships_status", "internships", ["status"])
    op.create_index(
        "ix_internships_status_deadline_category",
        "internships",
        ["status", "deadline", "category"],
    )
    op.create_index(
        "ix_internships_search_vector",
        "internships",
        ["search_vector"],
        postgresql_using="gin",
    )

    # Trigger to keep search_vector updated
    op.execute("""
        CREATE OR REPLACE FUNCTION internships_search_vector_update() RETURNS trigger AS $$
        BEGIN
            NEW.search_vector :=
                setweight(to_tsvector('english', coalesce(NEW.title, '')), 'A') ||
                setweight(to_tsvector('english', coalesce(NEW.description, '')), 'B') ||
                setweight(to_tsvector('english', coalesce(array_to_string(NEW.discipline_tags, ' '), '')), 'C');
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)
    op.execute("""
        CREATE TRIGGER internships_search_vector_trigger
        BEFORE INSERT OR UPDATE ON internships
        FOR EACH ROW EXECUTE FUNCTION internships_search_vector_update();
    """)

    # --- Applications ---
    op.create_table(
        "applications",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("internship_id", sa.Integer(), nullable=False),
        sa.Column(
            "status",
            sa.Enum(
                "submitted", "viewed", "shortlisted", "rejected", "accepted",
                name="applicationstatus",
            ),
            nullable=False,
            server_default="submitted",
        ),
        sa.Column("cover_letter", sa.Text(), nullable=True),
        sa.Column(
            "applied_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["student_id"], ["student_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["internship_id"], ["internships.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "student_id", "internship_id", name="uq_application_student_internship"
        ),
    )
    op.create_index("ix_applications_student_status", "applications", ["student_id", "status"])
    op.create_index(
        "ix_applications_internship_status", "applications", ["internship_id", "status"]
    )
    op.create_index("ix_applications_status", "applications", ["status"])

    # --- Saved internships ---
    op.create_table(
        "saved_internships",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("student_id", sa.Integer(), nullable=False),
        sa.Column("internship_id", sa.Integer(), nullable=False),
        sa.Column(
            "saved_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["student_id"], ["student_profiles.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["internship_id"], ["internships.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("student_id", "internship_id", name="uq_saved_student_internship"),
    )
    op.create_index("ix_saved_internships_student_id", "saved_internships", ["student_id"])


def downgrade() -> None:
    op.drop_table("saved_internships")
    op.drop_table("applications")
    op.execute("DROP TRIGGER IF EXISTS internships_search_vector_trigger ON internships")
    op.execute("DROP FUNCTION IF EXISTS internships_search_vector_update()")
    op.drop_table("internships")
    op.drop_table("employers")
    op.drop_table("student_profiles")
    op.drop_table("users")
    op.drop_table("disciplines")
    op.drop_table("industries")
    op.drop_table("universities")
    op.drop_table("districts")
    op.drop_table("divisions")
    op.execute("DROP TYPE IF EXISTS applicationstatus")
    op.execute("DROP TYPE IF EXISTS internshipcategory")
    op.execute("DROP TYPE IF EXISTS internshipstatus")
    op.execute("DROP TYPE IF EXISTS userrole")
