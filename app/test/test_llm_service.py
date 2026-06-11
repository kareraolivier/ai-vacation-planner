import json
import pytest
from unittest.mock import Mock, AsyncMock, patch
from app.services.llm_service import LLMService
from app.utils.llm_errors import LLMAPIError


@pytest.mark.asyncio
async def test_generate_itinerary_success():
    """Test successful itinerary generation"""

    mock_response = {
        "days": [
            {"day": 1, "activities": ["Visit Eiffel Tower", "Seine Cruise"]},
            {"day": 2, "activities": ["Louvre Museum", "Montmartre Tour"]}
        ]
    }

    with patch('openai.AsyncOpenAI') as mock_openai:
        mock_client = AsyncMock()
        mock_completion = AsyncMock()
        mock_completion.choices[0].message.content = json.dumps(mock_response)
        mock_client.chat.completions.create = AsyncMock(
            return_value=mock_completion)
        mock_openai.return_value = mock_client

        service = LLMService()
        result = await service.generate_itinerary(
            destination="Paris",
            days=2,
            budget=500,
            travel_style="budget"
        )

        assert len(result) == 2
        assert result[0]["day"] == 1


@pytest.mark.asyncio
async def test_generate_itinerary_api_error():
    """Test API error handling"""

    with patch('openai.AsyncOpenAI') as mock_openai:
        mock_client = AsyncMock()
        mock_client.chat.completions.create = AsyncMock(
            side_effect=Exception("API Error")
        )
        mock_openai.return_value = mock_client

        service = LLMService()

        with pytest.raises(LLMAPIError):
            await service.generate_itinerary(
                destination="Paris", days=2, budget=500, travel_style="budget"
            )
