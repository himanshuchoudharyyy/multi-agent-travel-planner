
from app.agents.base_agent import Agent, agentAsTool
from app.core.model_service import ModelService
from app.core.schemas import TripRequest
from app.tools.flight_tools import search_flights


def create_flight_agent():
    return Agent(
        name="Flight Agent",
        instructions="Find the cheapest suitable flight.",
        model_service=ModelService(),
        tools={
            "search_flights": search_flights
        },
        max_steps=5
    )


async def flight_handler(agent, request: TripRequest, retry: int = 0):

    flights = await agent.execute_tool(
        "search_flights",
        origin=request.origin or "Not specified",
        destination=request.destination,
        departure_date=request.departure_date,
        time_preference=request.time_preference,
        retry=retry
    )

    options = flights["flights"]

    if request.time_preference:
        preference = request.time_preference.lower()

        time_ranges = {
            "morning": (5, 12),
            "afternoon": (12, 17),
            "evening": (17, 22)
        }

        if preference not in time_ranges:
            raise ValueError(
                f"Unsupported time preference: {preference}"
            )

        start, end = time_ranges[preference]

        options = [
            flight for flight in options
            if start <= int(flight["departure_time"][:2]) < end
        ]

    if not options:
        raise ValueError(
            "No flights match the requested time preference"
        )

    cheapest = min(
        options,
        key=lambda flight: flight["price"]
    )

    return {
        "agent": "Flight Agent",
        "status": "success",
        "data_source": flights["data_source"],
        "retry": retry,
        "selected_flight": cheapest,
        "all_options": flights["flights"]
    }


run_flight_agent = agentAsTool(
    create_flight_agent,
    flight_handler
)
