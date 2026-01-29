from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict


class VehicleIn(BaseModel):
    manufacturer_name: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    horse_power: int = Field(..., ge=0)
    model_name: str = Field(..., min_length=1)
    model_year: int = Field(..., ge=1886)
    purchase_price: Decimal = Field(..., ge=0)
    fuel_type: str = Field(..., min_length=1)
    vin: str = Field(..., min_length=1)
    model_config = ConfigDict(extra="forbid")