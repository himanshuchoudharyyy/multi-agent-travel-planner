async def search_flights(
    origin: str,
    destination: str,
    departure_date: str,
    time_preference: str | None = None,
    retry: int = 0
):
    price_levels = [
        [8500, 8000, 9000],
        [7800, 7500, 8200],
        [7200, 7000, 7600]
    ]

    prices = price_levels[min(retry, 2)]

    return {
        "data_source": "MOCK_DEMO_DATA",
        "origin": origin,
        "destination": destination,
        "departure_date": departure_date,
        "time_preference": time_preference,
        "flights": [
            {
                "airline": "Demo Airways",
                "departure_time": "08:00",
                "arrival_time": "10:00",
                "price": prices[0]
            },
            {
                "airline": "Sample Air",
                "departure_time": "14:00",
                "arrival_time": "16:00",
                "price": prices[1]
            },
            {
                "airline": "Demo Express",
                "departure_time": "18:00",
                "arrival_time": "20:00",
                "price": prices[2]
            }
        ]
    }