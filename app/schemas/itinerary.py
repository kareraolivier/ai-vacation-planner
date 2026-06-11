from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime
from uuid import UUID


class DayActivity(BaseModel):
    day: int = Field(..., ge=1)
    activities: List[str] = Field(..., min_length=1)


class ItineraryCreate(BaseModel):
    trip_id: UUID
    days: Optional[List[DayActivity]] = None


class ItineraryResponse(BaseModel):
    id: UUID
    trip_id: UUID
    days: Optional[List[Dict[str, Any]]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ItineraryOutput(BaseModel):
    trip_id: UUID
    itinerary: Optional[List[Dict[str, Any]]] = None
    message: str
    ai_generated: bool = False


class AIGenerateRequest(BaseModel):
    preferences: Optional[List[str]] = Field(
        None, description="List of user preferences for itinerary generation (e.g., 'beach', 'hiking', 'family-friendly')")
    generate: bool = Field(
        False, description="Whether to generate a new itinerary or just return existing one")
