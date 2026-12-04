import re
import json


from app.core.model_service import ModelService
from app.core.schemas import TripRequest


async def parse_trip_request(user_message: str):

    model = ModelService()

    prompt = f"""
You are a travel request understanding agent.

Extract travel information from the user's message.

Return a JSON object with these fields:

{{
    "origin": null,
    "destination": null,
    "departure_date": null,
    "return_date": null,
    "guests": 1,
    "budget": null,
    "time_preference": null,
    "include_hotel": true,
    "missing_fields": []
}}

Rules:
1. Never invent missing travel details.
2. Use YYYY-MM-DD for dates.
3. If the user requests only a flight, set include_hotel to false.
4. If accommodation is requested, set include_hotel to true.
5. Flight searches require origin, destination and departure date.
6. Hotel searches also require a return date.
7. If a date has no year and the year is unclear, mark it missing.
8. Add missing required fields to missing_fields.
9. Return JSON only.

User request:
{user_message}
"""

    response = await model.generate(
        prompt,
        response_mime_type="application/json"
    )

    try:
        data = json.loads(response)

    except (json.JSONDecodeError, TypeError) as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {response!r}"
        ) from error

    if not isinstance(data, dict):
        raise ValueError("Gemini response must be a JSON object")

    missing = data.get("missing_fields") or []

    required_fields = [
        "origin",
        "destination",
        "departure_date"
    ]

    if data.get("include_hotel", True):
        required_fields.append("return_date")

    for field in required_fields:
        if not data.get(field):
            missing.append(field)

    missing = sorted(set(missing))

    if missing:
        return {
            "status": "needs_clarification",
            "missing_fields": missing,
            "message": "Please provide the missing travel details."
        }

    data.pop("missing_fields", None)

    budget = data.get("budget")

    if isinstance(budget, str):
        cleaned_budget = re.sub(
            r"[^0-9.]",
            "",
            budget.replace(",", "")
        )

        if not cleaned_budget:
            raise ValueError("Could not interpret the requested budget")

        data["budget"] = float(cleaned_budget)

    request = TripRequest.model_validate(data)

    return {
        "status": "success",
        "request": request
    }
