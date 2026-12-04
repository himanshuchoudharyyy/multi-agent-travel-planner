
# Multi-Agent Travel Planner — Architecture

## System Architecture

```mermaid
flowchart TD
    U["User"] --> UI["Frontend — HTML, CSS, JavaScript"]
    UI --> API["FastAPI Backend"]

    API --> WS["WebSocket"]
    API --> S["Supervisor Agent"]

    S --> P["Request Parser — Gemini"]
    P --> S

    S --> F["Flight Agent"]
    S --> H["Hotel Agent"]

    F --> FT["Flight Search Tool"]
    H --> HT["Hotel Search Tool"]

    FT --> FD["Flight Options"]
    HT --> HD["Hotel Options"]

    FD --> S
    HD --> S

    S --> B["Budget Validation — Python"]

    B --> D{"Within Budget?"}
    D -->|Yes| R["Generate Final Travel Plan"]
    D -->|No| RT["Retry with Cheaper Options"]

    RT --> F
    RT --> H

    R --> WS
    WS --> UI
    UI --> U
```

## Agent Responsibilities

| Component | Responsibility |
|---|---|
| Supervisor Agent | Coordinates specialists and validates the final travel plan |
| Request Parser | Extracts travel requirements from natural language |
| Flight Agent | Finds and selects suitable flight options |
| Hotel Agent | Finds and selects suitable hotel options |
| Flight Search Tool | Returns flight search results |
| Hotel Search Tool | Returns hotel search results |
| Budget Validation | Calculates total cost and checks the budget |
| WebSocket | Sends live agent activity to the frontend |

## Execution Flow

1. User submits a travel request.
2. Request Parser extracts structured travel information.
3. Supervisor Agent evaluates the request.
4. Flight Agent and Hotel Agent execute concurrently when accommodation is requested.
5. Each specialist uses its own search tool.
6. Supervisor calculates the combined cost using Python.
7. If the budget is exceeded, cheaper options are requested, with a maximum of two retries.
8. Supervisor generates the final travel plan.
9. Frontend displays the result and agent activity.

## Flight-Only Flow

When the user requests only a flight, the Supervisor delegates the task to the Flight Agent and does not invoke the Hotel Agent.
```
