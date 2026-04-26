from fastapi import APIRouter
from backend.modules.hospital.router import router as hospital_router

router = APIRouter()

@router.get("/")
def get_route():
    return {"message": "Welcome to Backend"}

router.include_router(hospital_router, prefix="/hospital", tags=["hospitals"])