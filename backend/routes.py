from fastapi import APIRouter
from backend.modules.hospital.router import router as hospital_router
from backend.modules.statistics.router import router as statistics_router
from backend.modules.department.router import router as department_router
from backend.modules.diagnosis.router import router as diagnosis_router
from backend.modules.procedure.router import router as procedure_router

router = APIRouter()

@router.get("/")
def get_route():
    return {"message": "Welcome to Backend"}

router.include_router(hospital_router, prefix="/hospitals", tags=["hospitals"])
router.include_router(statistics_router, prefix="/statistics", tags=["statistics"])
router.include_router(department_router, prefix="/departments", tags=["departments"])
router.include_router(diagnosis_router, prefix="/diagnoses", tags=["diagnoses"])
router.include_router(procedure_router, prefix="/procedures", tags=["procedures"])