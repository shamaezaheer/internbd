# Import all models to ensure they are registered with SQLAlchemy's metadata.
from app.models.application import Application, SavedInternship
from app.models.employer import Employer
from app.models.internship import Internship
from app.models.reference import Discipline, District, Division, Industry, University
from app.models.student import StudentProfile
from app.models.user import User, UserRole

__all__ = [
    "User",
    "UserRole",
    "StudentProfile",
    "Employer",
    "Internship",
    "Application",
    "SavedInternship",
    "University",
    "Industry",
    "Discipline",
    "District",
    "Division",
]
