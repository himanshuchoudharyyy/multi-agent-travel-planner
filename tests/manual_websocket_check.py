import asyncio
import json

import websockets


async def main():

    uri = "ws://127.0.0.1:8000/ws/travel"

    async with websockets.connect(uri) as websocket:

        await websocket.send(
            "Plan a trip from Chennai to Goa from January 15, "
            "2027 to January 18, 2027 for 2 people. "
            "My total budget is 15000 rupees. "
            "Include flights and hotels."
        )

        while True:

            response = json.loads(await websocket.recv())

            print(json.dumps(response, indent=2))

            if response.get("type") in ["result", "error"]:
                break


asyncio.run(main())