from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from app.repositories.itinerary import ItineraryRepository
from app.repositories.trip import TripRepository
from app.services.llm_service import LLMService
from app.schemas.itinerary import ItineraryCreate, ItineraryResponse, ItineraryOutput
from uuid import UUID


class ItineraryService:
    def __init__(self, db: Session):
        self.itinerary_repo = ItineraryRepository(db)
        self.trip_repo = TripRepository(db)
        self.llm_service = LLMService()

    async def create_itinerary(
        self,
        user_id: UUID,
        itinerary_data: ItineraryCreate,
        use_ai: bool = False
    ) -> Optional[ItineraryOutput]:
        """
        Create itinerary - either manually or AI-generated
        """
        # Verify trip belongs to user
        trip = self.trip_repo.get_user_trip(itinerary_data.trip_id, user_id)
        if not trip:
            return None

        days_list = None

        if use_ai:
            # Generate itinerary using AI
            days_list = await self.llm_service.generate_itinerary(
                destination=trip.destination.scalar(),
                days=trip.days,
                budget=trip.budget,
                travel_style=trip.trip_style,
                preferences=None  # Could be extended to include user preferences
            )
        else:
            # Use manually provided itinerary
            days_list = [day.model_dump() for day in itinerary_data.days]

        # Create or update itinerary
        itinerary = self.itinerary_repo.upsert_itinerary(
            trip_id=itinerary_data.trip_id,
            days=days_list
        )

        return ItineraryOutput(
            trip_id=itinerary.trip_id,
            itinerary=itinerary.days,
            message=f"Itinerary {'AI-generated ' if use_ai else ''}created successfully"
        )

    async def generate_ai_itinerary(
        self,
        user_id: UUID,
        trip_id: UUID
    ) -> Optional[Dict[str, Any]]:
        """
        Generate and save an AI itinerary for an existing trip
        """
        # Get the trip
        trip = self.trip_repo.get_user_trip(trip_id, user_id)
        if not trip:
            return None

        # Generate itinerary using AI
        days_list = await self.llm_service.generate_itinerary(
            destination=trip.destination,
            days=trip.days,
            budget=trip.budget,
            travel_style=trip.trip_style
        )

        # Save to database
        itinerary = self.itinerary_repo.upsert_itinerary(
            trip_id=trip_id,
            days=days_list
        )

        return {
            "trip_id": itinerary.trip_id,
            "itinerary": itinerary.days,
            "message": "AI-generated itinerary created successfully"
        }

    def get_trip_itinerary(
        self,
        user_id: UUID,
        trip_id: UUID
    ) -> Optional[ItineraryResponse]:
        """Get existing itinerary for a trip"""
        itinerary = self.itinerary_repo.get_trip_itinerary(trip_id, user_id)
        if not itinerary:
            return None

        return ItineraryResponse.model_validate(itinerary)
