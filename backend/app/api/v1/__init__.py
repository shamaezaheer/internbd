from fastapi import APIRouter

from app.api.v1 import admin, applications, auth, employers, internships, students

router = APIRouter(prefix="/api/v1")
router.include_router(auth.router)
router.include_router(internships.router)
router.include_router(applications.router)
router.include_router(employers.router)
router.include_router(students.router)
router.include_router(admin.router)
