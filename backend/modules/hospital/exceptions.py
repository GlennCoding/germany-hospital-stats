from fastapi import HTTPException


class HospitalNotFound(HTTPException):
    def __init__(self, hospital_id: int):
        super().__init__(status_code=404, detail=f"Hospital with ID {hospital_id} not found")


class HospitalYearNotFound(HTTPException):
    def __init__(self, hospital_id: int, year: int):
        super().__init__(status_code=404, detail=f"No data for hospital {hospital_id} in {year}")


class InvalidCoordinates(HTTPException):
    def __init__(self):
        super().__init__(status_code=422, detail="Invalid coordinates")


class InvalidRadius(HTTPException):
    def __init__(self):
        super().__init__(status_code=422, detail="radius_km must be between 0 and 500")