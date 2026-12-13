import os

os.environ["DATABASE_URL"] = "sqlite:///./test_aislana.db"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


@pytest.fixture(scope="module")
def client():
    if os.path.exists("test_aislana.db"):
        os.remove("test_aislana.db")
    with TestClient(app) as c:
        yield c
    os.remove("test_aislana.db")


def test_zones_and_materials(client):
    zones = client.get("/api/climate-zones").json()
    assert len(zones) == 9
    assert zones[4]["name"] == "Altoandino"
    assert len(client.get("/api/materials").json()) == 15


def test_assess_catalog_material(client):
    adobe = next(m for m in client.get("/api/materials").json() if m["name"] == "Adobe")
    res = client.post("/api/assessments", json={
        "material_id": adobe["id"], "thickness_mm": 300, "climate_zone_id": 5, "element": "wall",
    })
    assert res.status_code == 200
    body = res.json()
    assert body["meets_em110"] is False
    assert body["conductivity_estimated"] is False
    assert len(body["formula_trace"]) == 4


def test_assess_custom_material_with_estimate(client):
    res = client.post("/api/assessments", json={
        "custom_material": {"name": "Ichu panel", "density_kg_m3": 150, "category": "Natural fibers"},
        "thickness_mm": 80, "climate_zone_id": 5, "element": "roof",
    })
    assert res.status_code == 200
    body = res.json()
    assert body["conductivity_estimated"] is True
    low, high = body["estimate_range"]
    assert low < body["conductivity_used"] < high
    assert 0.02 < body["conductivity_used"] < 0.2


def test_rejects_both_material_sources(client):
    res = client.post("/api/assessments", json={
        "material_id": 1, "custom_material": {"name": "x", "density_kg_m3": 100, "category": "Natural fibers"},
        "thickness_mm": 50, "climate_zone_id": 5, "element": "wall",
    })
    assert res.status_code == 422
