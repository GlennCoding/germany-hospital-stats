from fastapi.testclient import TestClient
from hello import app

client = TestClient(app)

# Run with uv run pytest


def test_hello():
    response = client.get("/hello")
    assert response.status_code == 200


def test_diagnosis_search():
    response = client.post("/diagnosis/find", data={"id": "2645"})
    assert response.status_code == 200
    # assert response.json() == {"Hello": "Mars"}
