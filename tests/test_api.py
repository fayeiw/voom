from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pytest
from fastapi.testclient import TestClient

from app.main import app
import app.db as db


@pytest.fixture()
def client(tmp_path):
    db.DB_PATH = str(tmp_path / "test.db")
    db.init_db()
    return TestClient(app)


def valid_vehicle(vin="abc123"):
    return {
        "manufacturer_name": "Lamborghini",
        "description": "This is a super car, V8 engine, 700HP, 800Nm of torque",
        "horse_power": 700,
        "model_name": "Aventador SVJ",
        "model_year": 2011,
        "purchase_price": "258716.53",
        "fuel_type": "gasoline",
        "vin": vin,
    }


# tests if POST /vehicle creates a vehicle and returns 201
def test_post_creates_vehicle(client):
    r = client.post("/vehicle", json=valid_vehicle())
    assert r.status_code == 201

    body = r.json()
    assert body["vin"] == "ABC123"
    assert body["manufacturer_name"] == "Lamborghini"
    assert body["description"] == "This is a super car, V8 engine, 700HP, 800Nm of torque"
    assert body["horse_power"] == 700
    assert body["model_name"] == "Aventador SVJ"
    assert body["model_year"] == 2011
    assert body["fuel_type"] == "gasoline"


# tests if GET /vehicle returns a list containing created vehicles in VIN order
def test_get_vehicle_list_and_ordering(client):
    client.post("/vehicle", json=valid_vehicle("bbb222"))
    client.post("/vehicle", json=valid_vehicle("aaa111"))

    r = client.get("/vehicle")
    assert r.status_code == 200

    data = r.json()
    assert isinstance(data, list)

    vins = [v["vin"] for v in data]
    assert vins == sorted(vins)
    assert "AAA111" in vins
    assert "BBB222" in vins


# tests if GET /vehicle/{vin} is case-insensitive
def test_get_vehicle_by_vin_case_insensitive(client):
    client.post("/vehicle", json=valid_vehicle("abc123"))

    r = client.get("/vehicle/ABC123")
    assert r.status_code == 200
    assert r.json()["vin"] == "ABC123"


# tests if PUT /vehicle/{vin} replaces an existing vehicle
def test_put_replaces_vehicle(client):
    client.post("/vehicle", json=valid_vehicle("abc123"))

    updated = valid_vehicle("ABC123")
    updated["horse_power"] = 770
    updated["description"] = "updated"

    r = client.put("/vehicle/abc123", json=updated)
    assert r.status_code == 200

    body = r.json()
    assert body["vin"] == "ABC123"
    assert body["horse_power"] == 770
    assert body["description"] == "updated"


# tests if DELETE /vehicle/{vin} removes vehicle and returns 204
def test_delete_removes_vehicle(client):
    client.post("/vehicle", json=valid_vehicle("abc123"))

    r = client.delete("/vehicle/abc123")
    assert r.status_code == 204
    assert r.content == b""

    r = client.get("/vehicle/abc123")
    assert r.status_code == 404


# tests if POST returns 400 on malformed JSON
def test_post_malformed_json_returns_400(client):
    r = client.post(
        "/vehicle",
        content=b'{"vin": "X",',
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 400
    assert r.json() == {"detail": "Malformed JSON"}


# tests if PUT returns 400 on malformed JSON
def test_put_malformed_json_returns_400(client):
    r = client.put(
        "/vehicle/ABC123",
        content=b'{"vin": "X",',
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 400
    assert r.json() == {"detail": "Malformed JSON"}


# tests if POST returns 422 when a required field is missing
def test_missing_required_field_returns_422(client):
    payload = valid_vehicle()
    payload.pop("manufacturer_name")

    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 422 when a string field is null
def test_null_string_field_returns_422(client):
    payload = valid_vehicle()
    payload["model_name"] = None

    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 422 when a string is empty
def test_empty_string_returns_422(client):
    payload = valid_vehicle()
    payload["description"] = ""

    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 422 when an extra field is included
def test_extra_field_returns_422(client):
    payload = valid_vehicle()
    payload["color"] = "red"

    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 422 on negative numeric values
def test_negative_numeric_returns_422(client):
    payload = valid_vehicle()
    payload["horse_power"] = -1

    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 422 on invalid data types
def test_invalid_type_returns_422(client):
    payload = valid_vehicle()
    payload["horse_power"] = "fast"

    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 422 when VIN is empty
def test_empty_vin_returns_422(client):
    payload = valid_vehicle("")
    r = client.post("/vehicle", json=payload)
    assert r.status_code == 422


# tests if POST returns 409 on duplicate VIN
def test_duplicate_vin_returns_409(client):
    client.post("/vehicle", json=valid_vehicle("abc123"))
    r = client.post("/vehicle", json=valid_vehicle("abc123"))

    assert r.status_code == 409


# tests if POST returns 409 on duplicate VIN with different casing
def test_duplicate_vin_case_insensitive_returns_409(client):
    client.post("/vehicle", json=valid_vehicle("abc123"))
    r = client.post("/vehicle", json=valid_vehicle("ABC123"))

    assert r.status_code == 409


# tests if PUT returns 422 when VIN in path and body mismatch
def test_put_vin_mismatch_returns_422(client):
    client.post("/vehicle", json=valid_vehicle("ABC123"))

    payload = valid_vehicle("DEF999")
    r = client.put("/vehicle/ABC123", json=payload)

    assert r.status_code == 422


# tests if GET, PUT, DELETE return 404 on non-existent VIN
def test_not_found_behaviors(client):
    assert client.get("/vehicle/NOPE").status_code == 404
    assert client.put("/vehicle/NOPE", json=valid_vehicle("NOPE")).status_code == 404
    assert client.delete("/vehicle/NOPE").status_code == 404