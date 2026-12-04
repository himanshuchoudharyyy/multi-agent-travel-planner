
import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

from app.agents.supervisor_agent import run_supervisor_from_message


logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/travel")
async def travel_websocket(websocket: WebSocket):

    await websocket.accept()

    async def send_event(event):
        await websocket.send_json({
            "type": "agent_event",
            "data": event
        })

    try:
        user_message = await websocket.receive_text()

        await websocket.send_json({
            "type": "started",
            "message": "Travel planning started."
        })

        result = await run_supervisor_from_message(
            user_message,
            event_callback=send_event
        )

        await websocket.send_json({
            "type": "result",
            "data": result
        })

    except WebSocketDisconnect:
        logger.info("Travel client disconnected.")

    except Exception:
        logger.exception("Travel planning failed.")

        if websocket.client_state == WebSocketState.CONNECTED:
            await websocket.send_json({
                "type": "error",
                "message": "Unable to process the travel request."
            })

    finally:
        if (
            websocket.application_state == WebSocketState.CONNECTED
            and websocket.client_state == WebSocketState.CONNECTED
        ):
            await websocket.close()
