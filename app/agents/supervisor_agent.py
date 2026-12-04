
import asyncio

from app.core.schemas import TripRequest
from app.agents.flight_agent import run_flight_agent
from app.agents.hotel_agent import run_hotel_agent
from app.services.request_parser import parse_trip_request


MAX_RETRIES = 2


async def emit_event(callback, agent, status, message, retry=0):
    if callback:
        await callback({
            "agent": agent,
            "status": status,
            "message": message,
            "retry": retry
        })


def build_final_message(result):

    flight = result["flight"]["selected_flight"]
    hotel_result = result["hotel"]

    lines = [
        "Your Travel Plan",
        "",
        f"Flight: {flight['airline']}",
        f"Departure: {flight['departure_time']}",
        f"Arrival: {flight['arrival_time']}",
        f"Flight cost: ₹{result['flight_cost']:,.0f}",
    ]

    if hotel_result:
        hotel = hotel_result["selected_hotel"]

        lines.extend([
            "",
            f"Hotel: {hotel['hotel_name']}",
            f"Location: {hotel['location']}",
            f"Duration: {hotel['nights']} nights",
            f"Hotel cost: ₹{result['hotel_cost']:,.0f}",
        ])

    lines.extend([
        "",
        f"Total cost: ₹{result['total_cost']:,.0f}",
    ])

    budget = result["budget"]

    if budget is None:
        lines.append("No budget limit was provided.")

    elif result["within_budget"]:
        remaining = budget - result["total_cost"]

        lines.extend([
            f"Budget: ₹{budget:,.0f}",
            f"Remaining budget: ₹{remaining:,.0f}",
            "",
            "Your trip is within budget!",
        ])

    else:
        extra = result["total_cost"] - budget

        lines.extend([
            f"Budget: ₹{budget:,.0f}",
            f"Amount over budget: ₹{extra:,.0f}",
            "",
            "I could not find an option within your budget "
            "after 2 retries.",
            f"The closest available demo option costs "
            f"₹{result['total_cost']:,.0f}.",
            "You could increase your budget or consider "
            "changing your travel dates.",
        ])

    return "\n".join(lines)


async def run_supervisor(request: TripRequest, event_callback=None):

    include_hotel = request.include_hotel

    await emit_event(
        event_callback,
        "Supervisor Agent",
        "started",
        "Analyzing the travel request."
    )

    for retry in range(MAX_RETRIES + 1):

        await emit_event(
            event_callback,
            "Supervisor Agent",
            "delegating",
            f"Delegating travel search. Attempt {retry + 1}."
            ,
            retry
        )

        if include_hotel:

            await emit_event(
                event_callback,
                "Flight Agent",
                "started",
                "Searching for suitable flights.",
                retry
            )

            await emit_event(
                event_callback,
                "Hotel Agent",
                "started",
                "Searching for suitable hotels.",
                retry
            )

            flight_result, hotel_result = await asyncio.gather(
                run_flight_agent(request, retry),
                run_hotel_agent(request, retry)
            )

            await emit_event(
                event_callback,
                "Flight Agent",
                "completed",
                "Flight options retrieved.",
                retry
            )

            await emit_event(
                event_callback,
                "Hotel Agent",
                "completed",
                "Hotel options retrieved.",
                retry
            )

        else:
            await emit_event(
                event_callback,
                "Flight Agent",
                "started",
                "Searching for suitable flights.",
                retry
            )

            flight_result = await run_flight_agent(request, retry)
            hotel_result = None

            await emit_event(
                event_callback,
                "Flight Agent",
                "completed",
                "Flight options retrieved.",
                retry
            )

        flight_cost = flight_result["selected_flight"]["price"]

        hotel_cost = 0

        if hotel_result:
            hotel = hotel_result["selected_hotel"]
            hotel_cost = (
                hotel["price_per_night"] * hotel["nights"]
            )

        total_cost = flight_cost + hotel_cost

        await emit_event(
            event_callback,
            "Supervisor Agent",
            "validating",
            f"Checking total cost of ₹{total_cost:,.0f} against budget.",
            retry
        )

        if request.budget is None or total_cost <= request.budget:

            result = {
                "status": "success",
                "retry_count": retry,
                "flight": flight_result,
                "hotel": hotel_result,
                "flight_cost": flight_cost,
                "hotel_cost": hotel_cost,
                "total_cost": total_cost,
                "budget": request.budget,
                "within_budget": True,
            }

            result["message"] = build_final_message(result)

            await emit_event(
                event_callback,
                "Supervisor Agent",
                "completed",
                "Travel plan generated successfully.",
                retry
            )

            return result

    result = {
        "status": "budget_exceeded",
        "retry_count": MAX_RETRIES,
        "flight": flight_result,
        "hotel": hotel_result,
        "flight_cost": flight_cost,
        "hotel_cost": hotel_cost,
        "total_cost": total_cost,
        "budget": request.budget,
        "within_budget": False,
    }

    result["message"] = build_final_message(result)

    await emit_event(
        event_callback,
        "Supervisor Agent",
        "completed",
        "No available option fits the requested budget.",
        MAX_RETRIES
    )

    return result


async def run_supervisor_from_message(
    user_message: str,
    event_callback=None
):

    parsed = await parse_trip_request(user_message)

    if parsed["status"] != "success":
        return parsed

    request = parsed["request"]

    result = await run_supervisor(request, event_callback)

    return {
        "status": result["status"],
        "parsed_request": request.model_dump(),
        "travel_plan": result,
        "final_message": result["message"],
    }
