from __future__ import annotations

import sqlite3
from decimal import Decimal
from typing import Any, Dict, List, Optional

DB_PATH = "vehicles.db"


def vin_norm(vin: str) -> str:
    return (vin or "").strip().upper()


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    conn.execute("""
    CREATE TABLE IF NOT EXISTS vehicle (
        vin TEXT PRIMARY KEY COLLATE NOCASE,
        manufacturer_name TEXT NOT NULL,
        description TEXT NOT NULL,
        horse_power INTEGER NOT NULL,
        model_name TEXT NOT NULL,
        model_year INTEGER NOT NULL,
        purchase_price NUMERIC NOT NULL,
        fuel_type TEXT NOT NULL
    )
    """)
    conn.commit()
    conn.close()


def _row_to_vehicle_dict(r: sqlite3.Row) -> Dict[str, Any]:
    return {
        "vin": r["vin"],
        "manufacturer_name": r["manufacturer_name"],
        "description": r["description"],
        "horse_power": r["horse_power"],
        "model_name": r["model_name"],
        "model_year": r["model_year"],
        "purchase_price": str(r["purchase_price"]), 
        "fuel_type": r["fuel_type"],
    }


def fetch_all_vehicles() -> List[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        SELECT vin, manufacturer_name, description, horse_power, model_name,
               model_year, purchase_price, fuel_type
        FROM vehicle
        ORDER BY vin ASC;
        """
    )
    rows = cur.fetchall()
    conn.close()
    return [_row_to_vehicle_dict(r) for r in rows]


def fetch_vehicle_by_vin(vin: str) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    vin_n = vin_norm(vin)
    cur.execute(
        """
        SELECT vin, manufacturer_name, description, horse_power, model_name,
               model_year, purchase_price, fuel_type
        FROM vehicle
        WHERE vin = ?;
        """,
        (vin_n,),
    )
    r = cur.fetchone()
    conn.close()
    if r is None:
        return None
    return _row_to_vehicle_dict(r)


def insert_vehicle(vehicle: Dict[str, Any]) -> Dict[str, Any]:
    conn = get_conn()
    cur = conn.cursor()
    vin_n = vin_norm(vehicle.get("vin", ""))
    purchase_price = Decimal(str(vehicle.get("purchase_price")))

    cur.execute(
        """
        INSERT INTO vehicle (
            vin, manufacturer_name, description, horse_power, model_name,
            model_year, purchase_price, fuel_type
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """,
        (
            vin_n,
            vehicle["manufacturer_name"],
            vehicle["description"],
            int(vehicle["horse_power"]),
            vehicle["model_name"],
            int(vehicle["model_year"]),
            str(purchase_price),  
            vehicle["fuel_type"],
        ),
    )
    conn.commit()
    conn.close()
    created = fetch_vehicle_by_vin(vin_n)
    if created is None:
        raise RuntimeError("Insert did not work.")
    return created


def replace_vehicle(vin: str, vehicle: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    cur = conn.cursor()
    vin_path = vin_norm(vin)
    vin_body = vin_norm(vehicle.get("vin", ""))
    if vin_body != vin_path:
        conn.close()
        return None

    purchase_price = Decimal(str(vehicle.get("purchase_price")))

    cur.execute(
        """
        UPDATE vehicle
        SET manufacturer_name = ?,
            description = ?,
            horse_power = ?,
            model_name = ?,
            model_year = ?,
            purchase_price = ?,
            fuel_type = ?
        WHERE vin = ?;
        """,
        (
            vehicle["manufacturer_name"],
            vehicle["description"],
            int(vehicle["horse_power"]),
            vehicle["model_name"],
            int(vehicle["model_year"]),
            str(purchase_price),  
            vehicle["fuel_type"],
            vin_path,
        ),
    )
    conn.commit()
    updated_rows = cur.rowcount
    conn.close()
    if updated_rows == 0:
        return None
    return fetch_vehicle_by_vin(vin_path)


def delete_vehicle(vin: str) -> bool:
    conn = get_conn()
    cur = conn.cursor()
    vin_n = vin_norm(vin)
    cur.execute("DELETE FROM vehicle WHERE vin = ?;", (vin_n,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted