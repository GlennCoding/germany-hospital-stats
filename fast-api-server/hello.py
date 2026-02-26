from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

data = [
    (2645, 1, "F14.1", "Schädlicher Gebrauch von Kokain"),
    (2650, 1, "F14.2", "Abhängigkeit von Kokain"),
    (2651, 1, "F14.2", "Abhängigkeit von Kokainderivat"),
]


class Diagnosis(BaseModel):
    id: int
    icd: str
    description: str
    # amounts: list[int]


class SearchDiagnosisIsRequest(BaseModel):
    id: int | None = None
    text: str | None = None


@app.get("/hello")
def hello():
    return "hello world"


@app.get("/diagnosis/")
def get_diagnosis(id: int) -> Diagnosis:
    for d in data:
        if d[0] == id:
            return Diagnosis(id=d[0], icd=d[2], description=d[3])
    raise HTTPException(400, "Diagnosis not found")


@app.post("/diagnosis/find")
def find_diagnoses(request: SearchDiagnosisIsRequest) -> list[Diagnosis]:
    text_query = request.text.casefold() if request.text else None
    diagnoses: list[Diagnosis] = []

    for d in data:
        diagnosis = Diagnosis(id=d[0], icd=d[2], description=d[3])

        if request.id is not None and diagnosis.id != request.id:
            continue

        if text_query is not None:
            icd_match = text_query in diagnosis.icd.casefold()
            description_match = text_query in diagnosis.description.casefold()
            if not (icd_match or description_match):
                continue

        diagnoses.append(diagnosis)

    return diagnoses
