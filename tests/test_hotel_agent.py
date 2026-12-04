
import pytest

from app.agents.hotel_agent import hotel_handler
from app.core.schemas import TripRequest


class MockAgent:

    async def execute_tool(self, tool_name, **kwargs):
        self.received_nights = kwargs["nights"]

        return {
            "data_source": "MOCK_DEMO_DATA",
            "hotels": [
                {
                    "hotel_name": "Premium Hotel",
                    "location": "Goa",
                    "price_per_night": 4000,
                    "nights": kwargs["nights"],
                    "guests": kwargs["guests"]
                },
                {
                    "hotel_name": "Budget Hotel",
                    "location": "Goa",
                    "price_per_night": 2000,
                    "nights": kwargs["nights"],
                    "guests": kwargs["guests"]
                },
                {
                    "hotel_name": "Comfort Hotel",
                    "location": "Goa",
                    "price_per_night": 2500,
                    "nights": kwargs["nights"],
                    "guests": kwargs["guests"]
                }
            ]
        }


def make_request(
    departure_date="2027-01-15",
    return_date="2027-01-18"
):
    return TripRequest(
        origin="Chennai",
        destination="Goa",
        departure_date=departure_date,
        return_date=return_date,
        guests=2
    )


@pytest.mark.anyio
async def test_hotel_agent_selects_cheapest_total_stay():

    agent = MockAgent()

    result = await hotel_handler(agent, make_request())

    assert result["selected_hotel"]["hotel_name"] == "Budget Hotel"
    assert result["selected_hotel"]["price_per_night"] == 2000
    assert result["selected_hotel"]["nights"] == 3


@pytest.mark.anyio
async def test_hotel_agent_calculates_stay_duration():

    agent = MockAgent()

    await hotel_handler(agent, make_request())

    assert agent.received_nights == 3


@pytest.mark.anyio
async def test_hotel_agent_rejects_invalid_dates():

    agent = MockAgent()

    with pytest.raises(ValueError, match="Return date must be after departure date"):
        await hotel_handler(
            agent,
            make_request(
                departure_date="2027-01-18",
                return_date="2027-01-15"
            )
        )
