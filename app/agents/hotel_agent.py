
from datetime import date

from app.agents.base_agent import Agent, agentAsTool
from app.core.model_service import ModelService
from app.core.schemas import TripRequest
from app.tools.hotel_tools import search_hotels


def create_hotel_agent():
    return Agent(
        name="Hotel Agent",
        instructions="Find the cheapest suitable hotel.",
        model_service=ModelService(),
        tools={
            "search_hotels": search_hotels
        },
        max_steps=5
    )


async def hotel_handler(agent, request: TripRequest, retry: int = 0):

    if not request.return_date:
        raise ValueError("Return date is required for hotel search")

    nights = (
        date.fromisoformat(request.return_date)
        - date.fromisoformat(request.departure_date)
    ).days

    if nights <= 0:
        raise ValueError("Return date must be after departure date")

    hotels = await agent.execute_tool(
        "search_hotels",
        destination=request.destination,
        guests=request.guests,
        nights=nights,
        retry=retry
    )

    cheapest = min(
        hotels["hotels"],
        key=lambda hotel: (
            hotel["price_per_night"] * hotel["nights"]
        )
    )

    return {
        "agent": "Hotel Agent",
        "status": "success",
        "data_source": hotels["data_source"],
        "retry": retry,
        "selected_hotel": cheapest,
        "all_options": hotels["hotels"]
    }


run_hotel_agent = agentAsTool(
    create_hotel_agent,
    hotel_handler
)
