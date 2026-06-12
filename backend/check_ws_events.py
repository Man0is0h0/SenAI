import asyncio
import httpx
import websockets
import json

async def listen_ws(websocket, events_received):
    print("WebSocket listener task started.")
    try:
        while True:
            message = await asyncio.wait_for(websocket.recv(), timeout=15.0)
            event = json.loads(message)
            print(f"Received WebSocket Event: {event.get('event_type')}")
            events_received.append(event)
    except asyncio.TimeoutError:
        print("WebSocket listener timed out.")
    except Exception as e:
        print(f"WebSocket listener error: {e}")

async def trigger_replay():
    print("Triggering scenario replay...")
    await asyncio.sleep(1.0) # Give listener time to be ready
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post("http://127.0.0.1:8000/api/demo/replay/alice")
        print(f"REST API Response Status: {response.status_code}")
        print(f"REST API Response Body: {response.text}")

async def main():
    uri = "ws://127.0.0.1:8000/ws/events"
    events_received = []
    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to WebSocket successfully.")
            await asyncio.gather(
                listen_ws(websocket, events_received),
                trigger_replay()
            )
            print(f"Total events received: {len(events_received)}")
            if len(events_received) > 0:
                print("SUCCESS: WebSockets are actively broadcasting events!")
            else:
                print("FAILURE: No events received.")
    except Exception as e:
        import traceback
        print(f"An error occurred: {type(e).__name__}: {e}")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
