import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app

TEST_DATABASE_URL = "sqlite:///./test_kautilya.db"

engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_database():
    """Fresh tables before each test, dropped after."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_create_depot():
    response = client.post("/depots/", json={
        "name": "Test Depot",
        "region": "Rajasthan",
        "latitude": 26.9,
        "longitude": 75.8,
        "capacity": 500,
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Depot"
    assert "id" in data


def test_create_depot_rejects_invalid_capacity():
    response = client.post("/depots/", json={
        "name": "Bad Depot",
        "region": "Rajasthan",
        "latitude": 26.9,
        "longitude": 75.8,
        "capacity": -10,  # capacity must be > 0
    })
    assert response.status_code == 422


def test_get_depot_not_found():
    response = client.get("/depots/9999")
    assert response.status_code == 404


def test_create_and_list_incident():
    create_response = client.post("/incidents/", json={
        "title": "Test flood",
        "region": "Assam",
        "severity": 3,
        "description": "A test incident description.",
    })
    assert create_response.status_code == 201
    incident = create_response.json()
    assert incident["status"] == "open"

    list_response = client.get("/incidents/")
    assert list_response.status_code == 200
    assert len(list_response.json()) == 1


def test_incident_severity_out_of_range_rejected():
    response = client.post("/incidents/", json={
        "title": "Bad severity",
        "region": "Assam",
        "severity": 7,  # must be 1-5
        "description": "test",
    })
    assert response.status_code == 422


def test_update_incident_status():
    create_response = client.post("/incidents/", json={
        "title": "Test incident",
        "region": "Kerala",
        "severity": 2,
        "description": "test",
    })
    incident_id = create_response.json()["id"]

    patch_response = client.patch(f"/incidents/{incident_id}/status?new_status=resolved")
    assert patch_response.status_code == 200
    assert patch_response.json()["status"] == "resolved"


def test_update_incident_status_rejects_invalid_value():
    create_response = client.post("/incidents/", json={
        "title": "Test incident",
        "region": "Kerala",
        "severity": 2,
        "description": "test",
    })
    incident_id = create_response.json()["id"]

    patch_response = client.patch(f"/incidents/{incident_id}/status?new_status=not_a_real_status")
    assert patch_response.status_code == 400


def test_delete_depot():
    create_response = client.post("/depots/", json={
        "name": "To Delete",
        "region": "Bihar",
        "latitude": 25.0,
        "longitude": 85.0,
        "capacity": 100,
    })
    depot_id = create_response.json()["id"]

    delete_response = client.delete(f"/depots/{depot_id}")
    assert delete_response.status_code == 204

    get_response = client.get(f"/depots/{depot_id}")
    assert get_response.status_code == 404