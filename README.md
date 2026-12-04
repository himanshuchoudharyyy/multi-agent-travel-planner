# AI Multi-Agent Travel Planner

An AI-powered travel planning application built using Python, FastAPI, and Google Gemini.

The application uses a Supervisor Agent to coordinate specialist agents for flight and hotel searches, validate the combined cost against the user's budget, and generate a final travel plan.

## Features

- **Supervisor Agent:** Understands travel requests and coordinates specialist agents.
- **Flight Agent:** Searches flight options and selects the cheapest suitable flight based on time preference.
- **Hotel Agent:** Searches hotel options and selects the lowest-cost accommodation.
- **Parallel Execution:** Flight and Hotel Agents execute concurrently when accommodation is requested.
- **Budget Validation:** Calculates total trip costs using Python.
- **Retry Mechanism:** Requests cheaper options when the total exceeds the budget, with a maximum of two retries.
- **Live Agent Updates:** WebSocket communication displays agent activity in the frontend.
- **Flight-only Requests:** The Supervisor can skip the Hotel Agent when accommodation is not requested.
- **Agent Guardrails:** Each agent has a maximum execution step limit.

## Technology Stack

- Python 3.12
- Google Gemini API
- FastAPI
- Uvicorn
- Pydantic
- WebSockets
- HTML, CSS, JavaScript
- Pytest

## Architecture

The application follows a supervisor-based multi-agent architecture.

1. The user submits a natural-language travel request.
2. Gemini parses the request into structured travel information.
3. The Supervisor Agent evaluates the request and delegates tasks.
4. Flight and Hotel Agents execute their respective search tools concurrently.
5. The Supervisor calculates the combined cost using Python.
6. If the budget is exceeded, both specialists are asked for cheaper options, with a maximum of two retries.
7. The Supervisor generates the final travel plan.
8. The frontend displays the final result and live agent activity.

See [Architecture Diagram](docs/architecture.md).

## Project Structure

```text
multi-agent-travel-planner/
│
├── app/
│   ├── agents/
│   │   ├── base_agent.py
│   │   ├── flight_agent.py
│   │   ├── hotel_agent.py
│   │   └── supervisor_agent.py
│   │
│   ├── api/
│   │   ├── main.py
│   │   └── websocket.py
│   │
│   ├── core/
│   │   ├── model_service.py
│   │   └── schemas.py
│   │
│   ├── services/
│   │   └── request_parser.py
│   │
│   └── tools/
│       ├── flight_tools.py
│       └── hotel_tools.py
│
├── docs/
│   └── architecture.md
│
├── frontend/
│   └── index.html
│
├── tests/
│   ├── manual_websocket_check.py
│   ├── test_base_agent.py
│   ├── test_flight_agent.py
│   ├── test_hotel_agent.py
│   └── test_supervisor.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```powershell
git clone <your-repository-url>
cd multi-agent-travel-planner
```

### 2. Create a virtual environment

```powershell
python -m venv .venv
```

### 3. Activate the virtual environment

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```powershell
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure your Gemini API key and model names:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.8-flash
GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite
```

Never commit your actual `.env` file or API key to GitHub.

## Running the Application

### 1. Start the FastAPI server

From the project root:

```powershell
uvicorn app.api.main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

### 2. Open the frontend

Open `frontend/index.html` in your browser.

The frontend connects to the backend through:

```text
ws://127.0.0.1:8000/ws/travel
```

### 3. API documentation

Open the interactive Swagger documentation:

http://127.0.0.1:8000/docs

### 4. Health check

```text
GET /health
```

### 5. Generate a travel plan

Endpoint:

```text
POST /api/v1/travel/plan
```

Example request:

```json
{
  "message": "Plan a trip from Chennai to Goa from January 15, 2027 to January 18, 2027 for 2 people. My total budget is 15000 rupees. Include flights and hotels."
}
```

## Running Tests

Run the complete automated test suite:

```powershell
python -m pytest -v
```

The tests cover:

- Agent execution and maximum step limits.
- Flight selection and time preferences.
- Hotel selection and stay duration.
- Budget validation.
- Retry behavior and retry limits.
- Flight-only requests without invoking the Hotel Agent.

A separate manual WebSocket integration check can be executed using:

```powershell
python .\tests\manual_websocket_check.py
```

Make sure the FastAPI server is running before executing the manual WebSocket check.

## Assignment Test Scenarios

The application has been tested against these three scenarios:

### Scenario 1: Trip within budget

- Origin: Chennai
- Destination: Goa
- Travel dates: January 15–18, 2027
- Guests: 2
- Budget: ₹15,000

Expected result: A travel plan costing ₹14,600.

### Scenario 2: Trip exceeding budget

Same travel details with a budget of ₹12,000.

Expected result: The Supervisor performs two retries and returns the closest available demo option costing ₹12,100.

### Scenario 3: Flight-only request

Request a flight from Chennai to Goa without accommodation.

Expected result: Only the Flight Agent executes. The Hotel Agent is not invoked.

## Important: Demo Data

The current flight and hotel search tools use deterministic mock data for demonstration and testing.

They do not connect to live airline inventory, hotel booking platforms, or real-time availability services.

The application demonstrates multi-agent coordination, tool execution, parallel processing, budget validation, and retry logic.

## Future Improvements

- Integrate real flight and hotel search APIs.
- Add real-time pricing and availability.
- Persist travel plans and search history.
- Add user authentication.
- Improve agent observability and error handling.

## License

This project is available for educational and demonstration purposes.
