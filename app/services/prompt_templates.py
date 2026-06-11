from typing import Dict, Any, List
from jinja2 import Template


class PromptTemplates:
    """Advanced prompt templates with variables"""

    @staticmethod
    def get_system_prompt() -> str:
        return """You are an expert travel planner AI with deep knowledge of destinations worldwide.

CAPABILITIES:
- Create realistic, actionable itineraries
- Suggest specific venues, restaurants, and attractions
- Consider travel logistics and timing
- Work within budget constraints
- Adapt to different travel styles

RESPONSE FORMAT:
Always respond with valid JSON:
{
  "days": [
    {
      "day": 1,
      "activities": ["9:00 AM - Activity 1", "12:00 PM - Activity 2", ...]
    }
  ],
  "estimated_cost": 500.00,
  "tips": ["Tip 1", "Tip 2"]
}

QUALITY GUIDELINES:
- Be specific (use real place names)
- Be realistic (consider travel time)
- Be balanced (not too rushed)
- Include cultural context
- Note any seasonal considerations"""

    @staticmethod
    def get_user_prompt_template() -> str:
        return Template("""
Create a {{ days }}-day itinerary for {{ destination }}.

TRIP SPECIFICATIONS:
- Duration: {{ days }} days
- Total Budget: ${{ "%.2f"|format(budget) }}
- Travel Style: {{ travel_style }}
{% if preferences %}
- Preferences: {{ preferences | join(", ") }}
{% endif %}

BUDGET GUIDELINES:
{% if travel_style == "budget" %}
- Focus on free attractions
- Suggest affordable local eateries ($10-15/meal)
- Use public transportation
- Include hostel/budget accommodation suggestions
{% elif travel_style == "luxury" %}
- Premium experiences and fine dining
- Private tours and transfers
- High-end accommodation
- VIP access where possible
{% elif travel_style == "family" %}
- Kid-friendly activities
- Easy pacing (2-3 activities per day)
- Family restaurants
- Include break times and rest periods
{% elif travel_style == "adventure" %}
- Outdoor and active experiences
- Unique local adventures
- Off-the-beaten-path locations
- Physical activity variety
{% endif %}

REQUIREMENTS:
1. Each day must have 3-5 specific activities
2. Include meal suggestions (breakfast, lunch, dinner)
3. Add timing estimates (morning, afternoon, evening)
4. Mention transportation between activities
5. Stay strictly within {{ destination }}
6. Keep total costs under ${{ "%.2f"|format(budget) }}

Return ONLY valid JSON with days array as shown in the system prompt.
""")

    @staticmethod
    def get_enhancement_prompt(current_itinerary: List[Dict]) -> str:
        """Prompt for improving existing itineraries"""
        return f"""
Review and enhance this itinerary:

Current itinerary: {current_itinerary}

Suggest improvements by:
1. Adding specific venue names
2. Improving timing/logistics
3. Including local tips
4. Adding cultural notes

Return enhanced version in same JSON format.
"""
