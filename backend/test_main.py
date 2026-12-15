import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import schemas
from database import Base
from main import app, get_db

#Temp database from RAM for the test
engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
TestingSession = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def override_get_db():
    db = TestingSession()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

#New tables for every test
@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

CAR = {
    "manufacturer": "BMW", "model": "535d", "registration_number": "06D12345",
    "year": 2006, "fuel": "Diesel", "mileage": 200000, "displacement": 3.0,
}
TASK = {"title": "Steering rack change", "description": "Leaking", "priority": "high", "price": 450, "hours": 4}

def make_car(**changes):
    return client.post("/cars/", json={**CAR, **changes})

def make_task(car_id, **changes):
    return client.post(f"/cars/{car_id}/tasks", json={**TASK, **changes})


#Unit testing, validating the user input
def test_valid_car_schema():
    car = schemas.CarCreate(**CAR)
    assert car.manufacturer == "BMW"

@pytest.mark.parametrize("field, value", [
    ("year", 1800), ("mileage", -5), ("displacement", 0),
    ("fuel", "Steam"), ("manufacturer", ""),
])
def test_invalid_car_schema(field, value):
    with pytest.raises(ValidationError):
        schemas.CarCreate(**{**CAR, field: value})

@pytest.mark.parametrize("field, value", [
    ("priority", "urgent"), ("price", -10), ("hours", -1), ("title", ""),
])
def test_invalid_task_schema(field, value):
    with pytest.raises(ValidationError):
        schemas.TaskCreate(**{**TASK, field: value})


#Integration testing the apps car endpoints
def test_create_car():
    res = make_car()
    assert res.status_code == 201
    assert res.json()["registration_number"] == "06D12345"
    assert "id" in res.json()

def test_list_cars():
    make_car()
    make_car(registration_number="10D3005")
    res = client.get("/cars/")
    assert res.status_code == 200
    assert len(res.json()) == 2

def test_get_car():
    car_id = make_car().json()["id"]
    res = client.get(f"/cars/{car_id}")
    assert res.status_code == 200
    assert res.json()["model"] == "535d"

def test_get_missing_car_returns_404():
    assert client.get("/cars/999").status_code == 404

def test_duplicate_registration_rejected():
    make_car()
    res = make_car()
    assert res.status_code == 400

def test_invalid_car_rejected_by_api():
    res = make_car(year=1800)
    assert res.status_code == 422

def test_update_car():
    car_id = make_car().json()["id"]
    res = client.put(f"/cars/{car_id}", json={**CAR, "mileage": 280000})
    assert res.status_code == 200
    assert res.json()["mileage"] == 280000

def test_delete_car():
    car_id = make_car().json()["id"]
    assert client.delete(f"/cars/{car_id}").status_code == 200
    assert client.get(f"/cars/{car_id}").status_code == 404

#Integration testing the apps task endpoints
def test_create_and_list_tasks():
    car_id = make_car().json()["id"]
    res = make_task(car_id)
    assert res.status_code == 201
    assert res.json()["completed"] is False
    tasks = client.get(f"/cars/{car_id}/tasks").json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Steering rack change"

def test_task_for_missing_car_returns_404():
    assert make_task(999).status_code == 404

def test_invalid_task_rejected_by_api():
    car_id = make_car().json()["id"]
    assert make_task(car_id, priority="urgent").status_code == 422

def test_toggle_task():
    car_id = make_car().json()["id"]
    task_id = make_task(car_id).json()["id"]
    assert client.patch(f"/tasks/{task_id}/toggle").json()["completed"] is True
    assert client.patch(f"/tasks/{task_id}/toggle").json()["completed"] is False

def test_delete_task():
    car_id = make_car().json()["id"]
    task_id = make_task(car_id).json()["id"]
    assert client.delete(f"/tasks/{task_id}").status_code == 200
    assert client.get(f"/cars/{car_id}/tasks").json() == []

def test_deleting_car_deletes_its_tasks():
    car_id = make_car().json()["id"]
    task_id = make_task(car_id).json()["id"]
    client.delete(f"/cars/{car_id}")
    assert client.patch(f"/tasks/{task_id}/toggle").status_code == 404

#PDF Export feature, tests written before development.
#Unit testing the mathemathics for invoice prices, vat, total, etc.
def test_calculate_invoice():
    from main import calculate_invoice
    tasks = [
        {"price": 450, "hours": 6},
        {"price": 200, "hours": 2.5},
        {"price": None, "hours": None}
    ]

    quote = calculate_invoice(tasks, hourly_rate=60, vat=23)
    assert quote["parts"] == pytest.approx(650)
    assert quote["labour"] == pytest.approx(510)
    assert quote["total"] == pytest.approx(1160)
    assert quote["vat_amount"] == pytest.approx(266.8)
    assert quote["total+vat"] == pytest.approx(1426.8)

def test_calculate_invoice_no_task():
    from main import calculate_invoice
    quote = calculate_invoice([], hourly_rate=60, vat=23)
    assert quote["total"] == 0

#Integration test for the PDF export endpoint
QUOTE = {"hourly_rate": 60, "vat": 23}

def test_exportPDF():
    car_id = make_car().json()["id"]
    make_task(car_id)
    res = client.post(f"/cars/{car_id}/export", json=QUOTE)
    assert res.status_code ==200
    assert res.headers["content-type"] == "application/pdf"
    assert res.content.startswith(b"%PDF")

def test_exportPDF_missing_cars():
    res = client.post("/cars/999/export", json=QUOTE)
    assert res.status_code == 404
    assert res.json()["detail"] == "Car not found"

@pytest.mark.parametrize("rate, vat", [(-10, 23), (60, -5), (60, 150)])
def test_export_pdf_input_reject(rate, vat):
    car_id = make_car().json()["id"]
    res = client.post(f"/cars/{car_id}/export", json={"hourly_rate": rate, "vat": vat})
    assert res.status_code == 422