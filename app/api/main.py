
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.agents.supervisor_agent import run_supervisor_from_message
from app.api.websocket import router as websocket_router


app = FastAPI(
    title="Multi-Agent Travel Planner",
    description="AI-powered travel planning using Gemini and specialist agents",
    version="1.0.0"
)

app.include_router(websocket_router)


class TravelPlanRequest(BaseModel):
    message: str = Field(min_length=5, max_length=2000)


@app.get("/")
async def home():
    return {
        "message": "Multi-Agent Travel Planner API is running"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


@app.post("/api/v1/travel/plan")
async def create_travel_plan(request: TravelPlanRequest):

    try:
        result = await run_supervisor_from_message(
            request.message
        )

        return result

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the travel request."
        )
