from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import List

from fastapi import FastAPI, status
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="Venue Booker FastAPI", version="1.0.0")

class VenueType(str, Enum):
    HALL = "HALL"
    LAWN = "LAWN"
    TERRACE = "TERRACE"

class Venue(BaseModel):
    model_config = ConfigDict(use_enum_values=True)
    name: str = Field(..., min_length=1, max_length=150)
    city: str = Field(..., min_length=1, max_length=100)
    venue_type: VenueType
    capacity: int = Field(..., ge=10, description="Capacity must be at least 10")
    price_per_day: Decimal = Field(..., gt=0, max_digits=12, decimal_places=2)
    is_outdoor: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class PriceHintInput(BaseModel):
    capacity: int = Field(..., ge=10)
    is_outdoor: bool

class PriceHintOutput(BaseModel):
    suggested_price: float

venues: List[Venue] = []

@app.get("/")
def home():
    return {"message": "Venue Booker FastAPI is running", "docs": "/docs"}

@app.get("/venues", response_model=List[Venue])
def get_venues():
    return venues

@app.post("/venues", response_model=Venue, status_code=status.HTTP_201_CREATED)
def create_venue(venue: Venue):
    venues.append(venue)
    return venue

@app.post("/price-hint", response_model=PriceHintOutput)
def price_hint(data: PriceHintInput):
    suggested = data.capacity * 150 + (5000 if data.is_outdoor else 0)
    return {"suggested_price": float(suggested)}
