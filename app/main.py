from __future__ import annotations

import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

from fastapi.exceptions import RequestValidationError
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.encoders import jsonable_encoder

from app.db import (
    init_db,
    fetch_all_vehicles,
    fetch_vehicle_by_vin,
    insert_vehicle,
    replace_vehicle,
    delete_vehicle,
    vin_norm,
)
from app.models import VehicleIn


app = FastAPI(
    title="Vehicles API",
    root_path="/api/v1",
)

@app.exception_handler(RequestValidationError)
@app.exception_handler(RequestValidationError)
def validation_exception_handler(request: Request, exc: RequestValidationError):
    for error in exc.errors():
        if error["type"] == "json_invalid":
            return JSONResponse(
                status_code=400,
                content={"detail": "Malformed JSON"},
            )

    return JSONResponse(
        status_code=422,
        content=jsonable_encoder({"detail": exc.errors()}),
    )



@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/vehicle", status_code=200)
def list_vehicles():
    return fetch_all_vehicles()


@app.post("/vehicle", status_code=201)
def create_vehicle(vehicle: VehicleIn):
    try:
        return insert_vehicle(vehicle.model_dump())
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="A vehicle with this VIN already exist.",
        )


@app.get("/vehicle/{vin}", status_code=200)
def read_vehicle(vin: str):
    found = fetch_vehicle_by_vin(vin)
    if not found:
        raise HTTPException(
            status_code=404,
            detail="The vehicle cannot be found.",
        )
    return found


@app.put("/vehicle/{vin}", status_code=200)
def put_vehicle(vin: str, vehicle: VehicleIn):
    if vin_norm(vehicle.vin) != vin_norm(vin):
        raise HTTPException(
            status_code=422,
            detail="There is a discrepancy between the VIN in body and the VIN in path.",
        )

    updated = replace_vehicle(vin, vehicle.model_dump())
    if not updated:
        raise HTTPException(
            status_code=404,
            detail="The vehicle cannot be found.",
        )
    return updated


@app.delete("/vehicle/{vin}", status_code=204)
def remove_vehicle(vin: str):
    ok = delete_vehicle(vin)
    if not ok:
        raise HTTPException(
            status_code=404,
            detail="The vehicle cannot be found.",
        )
    return Response(status_code=204)