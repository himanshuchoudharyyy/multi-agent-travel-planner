from pydantic import BaseModel, Field


class TripRequest(BaseModel):
    origin: str | None = None
    destination: str
    departure_date: str
    return_date: str | None = None
    guests: int = 1
    budget: float | None = None
    time_preference: str | None = None
    include_hotel: bool = True


class FlightOption(BaseModel):
    airline: str
    departure_time: str
    arrival_time: str
    price: float


class HotelOption(BaseModel):
    hotel_name: str
    location: str
    price_per_night: float
    nights: int
    guests: int


class AgentResult(BaseModel):
    agent_name: str
    status: str
    message: str
    data: dict = Field(default_factory=dict)