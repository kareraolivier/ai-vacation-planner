import json
import asyncio
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI, APIError, RateLimitError, APITimeoutError
from openai import AsyncOpenAI
from app.core.config import settings
from app.utils.llm_errors import (
    LLMAPIError, LLMError, LLMRateLimitError,
    LLMInvalidResponseError, LLMTimeoutError
)


class LLMService:
    def __init__(self):
        """Initialize LLM service with OpenAI client"""
        self.max_retries = 3
        self.retry_delay = 1
        if not settings.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY not configured in .env file")

        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.LLM_MODEL
        self.temperature = settings.LLM_TEMPERATURE
        self.max_tokens = settings.LLM_MAX_TOKENS

    async def generate_itinerary_with_retry(
        self,
        destination: str,
        days: int,
        budget: float,
        travel_style: str,
        max_retries: int = 3
    ) -> List[Dict[str, Any]]:
        """Generate itinerary with automatic retry on failure"""

        for attempt in range(max_retries):
            try:
                return await self.generate_itinerary(
                    destination, days, budget, travel_style
                )
            except (LLMAPIError, LLMRateLimitError, LLMTimeoutError) as e:
                if attempt == max_retries - 1:
                    raise
                await asyncio.sleep(self.retry_delay * (attempt + 1))
            except Exception as e:
                # Don't retry on unexpected errors
                raise LLMError(f"Unexpected error: {str(e)}")

        raise LLMError("Max retries exceeded")

    async def generate_itinerary(
        self,
        itinerary: Any
    ) -> List[Dict[str, Any]]:
        """Generate itinerary with error handling"""

        try:
            # Build prompts
            system_prompt = self._build_system_prompt()
            user_prompt = self._build_user_prompt(
                itinerary.destination, itinerary.days, itinerary.budget, itinerary.travel_style, itinerary.preferences
            )

            # Call API with timeout
            response = await asyncio.wait_for(
                self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                    response_format={"type": "json_object"}
                ),
                timeout=30.0  # 30 second timeout
            )

            # Parse response
            itinerary_text = response.choices[0].message.content
            if not itinerary_text:
                raise LLMInvalidResponseError("Empty response from LLM")

            itinerary_data = json.loads(itinerary_text)
            return self._format_itinerary(itinerary_data, itinerary.days)

        except RateLimitError as e:
            raise LLMRateLimitError(f"Rate limit exceeded: {str(e)}")
        except APITimeoutError as e:
            raise LLMTimeoutError(f"Request timeout: {str(e)}")
        except APIError as e:
            raise LLMAPIError(f"API error: {str(e)}")
        except json.JSONDecodeError as e:
            raise LLMInvalidResponseError(f"Invalid JSON response: {str(e)}")
        except Exception as e:
            raise LLMError(f"Unexpected error: {str(e)}")

    def _build_system_prompt(self) -> str:
        """Build the system prompt that defines the LLM's role"""
        return """You are an expert travel planner AI assistant. Your task is to create detailed, realistic, and practical travel itineraries.

IMPORTANT RULES:
1. Always respond with valid JSON only (no markdown, no extra text)
2. The JSON must have a "days" array
3. Each day must have "day" (integer) and "activities" (array of strings)
4. Activities should be specific, real places/experiences
5. Consider realistic travel times between locations
6. Include a mix of: attractions, meals, rest periods, cultural experiences
7. Respect budget constraints (suggest free/cheap activities for budget trips)
8. Ensure activities are actually in the destination city/country
9. Be culturally appropriate and practical

Example output format:
{
  "days": [
    {"day": 1, "activities": ["Morning: Visit Eiffel Tower", "Lunch: Café near Tower", "Afternoon: Seine River cruise", "Evening: Dinner at local bistro"]},
    {"day": 2, "activities": ["Morning: Louvre Museum", "Afternoon: Montmartre walking tour", "Evening: Cabaret show"]}
  ]
}"""

    def _build_user_prompt(
        self,
        destination: str,
        days: int,
        budget: float,
        travel_style: str,
        preferences: Optional[List[str]] = None
    ) -> str:
        """Build the user prompt with trip details"""

        # Budget category descriptions
        budget_categories = {
            "budget": "economy options, free attractions, street food, public transportation",
            "luxury": "high-end experiences, fine dining, private tours, 5-star hotels",
            "family": "family-friendly activities, kid-approved attractions, easy pacing",
            "adventure": "outdoor activities, active experiences, unique challenges"
        }

        budget_description = budget_categories.get(
            travel_style, "moderate options")

        prompt = f"""Create a {days}-day itinerary for {destination}.

TRIP DETAILS:
- Destination: {destination}
- Duration: {days} days
- Budget: ${budget:.2f} USD total
- Travel Style: {travel_style} ({budget_description})
"""

        if preferences:
            preferences_text = ", ".join(preferences)
            prompt += f"- Preferences: {preferences_text}\n"

        prompt += f"""
REQUIREMENTS:
1. Spread activities across all {days} days
2. Keep total estimated costs under ${budget:.2f}
3. Focus only on real places in {destination}
4. Include specific venue/attraction names
5. Provide realistic timing suggestions
6. Balance activities (not too packed, not too empty)
7. Include meal suggestions appropriate for budget

Return ONLY valid JSON with the structure shown in the system prompt."""

        return prompt

    def _format_itinerary(
        self,
        itinerary_data: Dict[str, Any],
        expected_days: int
    ) -> List[Dict[str, Any]]:
        """Format and validate the LLM response"""

        # Check if response has days
        if "days" not in itinerary_data:
            raise ValueError("LLM response missing 'days' field")

        days_list = itinerary_data["days"]

        # Validate we have the right number of days
        if len(days_list) != expected_days:
            if len(days_list) < expected_days:
                for i in range(len(days_list) + 1, expected_days + 1):
                    days_list.append({
                        "day": i,
                        "activities": [f"Day {i} - Explore more of {self.destination}"]
                    })
            else:
                days_list = days_list[:expected_days]

        formatted_days = []
        for day in days_list:
            formatted_days.append({
                "day": day.get("day", len(formatted_days) + 1),
                "activities": day.get("activities", ["Free day to explore"])
            })

        return formatted_days


# Optional: Anthropic Claude support
class ClaudeLLMService:
    """Alternative LLM service using Anthropic's Claude"""

    def __init__(self):
        import anthropic
        self.client = anthropic.AsyncAnthropic(
            api_key=settings.ANTHROPIC_API_KEY)  # type: ignore
        self.model = "claude-3-sonnet-20240229"
