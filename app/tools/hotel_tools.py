async def search_hotels(
    destination: str,
    guests: int,
    nights: int,
    retry: int = 0
):
    price_levels = [
        [2500, 2200, 3000],
        [2000, 1900, 2300],
        [1800, 1700, 2100]
    ]

    prices = price_levels[min(retry, 2)]

    return {
        "data_source": "MOCK_DEMO_DATA",
        "destination": destination,
        "hotels": [
            {
                "hotel_name": "Demo Beach Resort",
                "location": destination,
                "price_per_night": prices[0],
                "nights": nights,
                "guests": guests
            },
            {
                "hotel_name": "Sample Comfort Hotel",
                "location": destination,
                "price_per_night": prices[1],
                "nights": nights,
                "guests": guests
            },
            {
                "hotel_name": "Demo Premium Stay",
                "location": destination,
                "price_per_night": prices[2],
                "nights": nights,
                "guests": guests
            }
        ]
    }