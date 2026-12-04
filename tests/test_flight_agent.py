
import pytest

from app.agents.flight_agent import flight_handler
from app.core.schemas import TripRequest


class MockAgent:

    async def execute_tool(self, tool_name, **kwargs):
        return {
            "data_source": "MOCK_DEMO_DATA",
            "flights": [
                {
                    "airline": "Morning Air",
                    "departure_time": "08:00",
                    "arrival_time": "10:00",
                    "price": 8500
                },
                {
                    "airline": "Afternoon Air",
                    "departure_time": "14:00",
                    "arrival_time": "16:00",
                    "price": 7000
                },
                {
                    "airline": "Evening Air",
                    "departure_time": "18:00",
                    "arrival_time": "20:00",
                    "price": 6000
                }
            ]
        }


@pytest.mark.anyio
async def test_flight_agent_selects_cheapest_morning_flight():

    request = TripRequest(
        origin="Chennai",
        destination="Goa",
        departure_date="2027-01-15",
        time_preference="morning",
        include_hotel=False
    )

    result = await flight_handler(MockAgent(), request)

    assert result["selected_flight"]["airline"] == "Morning Air"
    assert result["selected_flight"]["price"] == 8500


@pytest.mark.anyio
async def test_flight_agent_selects_cheapest_without_preference():

    request = TripRequest(
        origin="Chennai",
        destination="Goa",
        departure_date="2027-01-15",
        include_hotel=False
    )

    result = await flight_handler(MockAgent(), request)

    assert result["selected_flight"]["airline"] == "Evening Air"
    assert result["selected_flight"]["price"] == 6000
