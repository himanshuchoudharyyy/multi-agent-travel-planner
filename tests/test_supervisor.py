
import asyncio

from app.core.schemas import TripRequest
from app.agents import supervisor_agent


def mock_flight_agent(request, retry=0):
    prices = [8000, 7500, 7000]

    return asyncio.sleep(0, result={
        "agent": "Flight Agent",
        "status": "success",
        "selected_flight": {
            "airline": "Test Airways",
            "departure_time": "08:00",
            "arrival_time": "10:00",
            "price": prices[retry]
        }
    })


def mock_hotel_agent(request, retry=0):
    prices = [2200, 1900, 1700]

    return asyncio.sleep(0, result={
        "agent": "Hotel Agent",
        "status": "success",
        "selected_hotel": {
            "hotel_name": "Test Hotel",
            "location": request.destination,
            "price_per_night": prices[retry],
            "nights": 3,
            "guests": request.guests
        }
    })


def make_request(budget, include_hotel=True):
    return TripRequest(
        origin="Chennai",
        destination="Goa",
        departure_date="2027-01-15",
        return_date="2027-01-18" if include_hotel else None,
        guests=2,
        budget=budget,
        include_hotel=include_hotel
    )


def test_trip_fits_budget(monkeypatch):
    monkeypatch.setattr(
        supervisor_agent,
        "run_flight_agent",
        mock_flight_agent
    )
    monkeypatch.setattr(
        supervisor_agent,
        "run_hotel_agent",
        mock_hotel_agent
    )

    result = asyncio.run(
        supervisor_agent.run_supervisor(make_request(15000))
    )

    assert result["status"] == "success"
    assert result["total_cost"] == 14600
    assert result["within_budget"] is True
    assert result["retry_count"] == 0



def test_trip_exceeds_budget_after_retries(monkeypatch):

    flight_calls = []
    hotel_calls = []

    def tracked_flight_agent(request, retry=0):
        flight_calls.append(retry)
        return mock_flight_agent(request, retry)

    def tracked_hotel_agent(request, retry=0):
        hotel_calls.append(retry)
        return mock_hotel_agent(request, retry)

    monkeypatch.setattr(
        supervisor_agent,
        "run_flight_agent",
        tracked_flight_agent
    )
    monkeypatch.setattr(
        supervisor_agent,
        "run_hotel_agent",
        tracked_hotel_agent
    )

    result = asyncio.run(
        supervisor_agent.run_supervisor(make_request(12000))
    )

    assert result["status"] == "budget_exceeded"
    assert result["total_cost"] == 12100
    assert result["retry_count"] == 2
    assert result["within_budget"] is False

    # Verify initial attempt plus exactly two retries
    assert flight_calls == [0, 1, 2]
    assert hotel_calls == [0, 1, 2]


def test_flight_only_does_not_call_hotel(monkeypatch):
    monkeypatch.setattr(
        supervisor_agent,
        "run_flight_agent",
        mock_flight_agent
    )

    async def hotel_should_not_run(*args, **kwargs):
        raise AssertionError("Hotel Agent should not be called")

    monkeypatch.setattr(
        supervisor_agent,
        "run_hotel_agent",
        hotel_should_not_run
    )

    result = asyncio.run(
        supervisor_agent.run_supervisor(
            make_request(10000, include_hotel=False)
        )
    )

    assert result["status"] == "success"
    assert result["hotel"] is None
    assert result["total_cost"] == 8000
    assert result["retry_count"] == 0
