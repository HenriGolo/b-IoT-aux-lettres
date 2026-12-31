
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from datetime import datetime

app = FastAPI(title="Test Server")


# Connected WebSocket clients
connected_clients: list[WebSocket] = []


@app.get("/")
def root():
    return {
        "message": "Test server is running"
    }


@app.get("/status")
def get_status():
    print(f"[{datetime.now()}] Status requested")

    return {
        "status": "online",
        "device": "Test Server",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/command")
def receive_command(data: dict):
    print(f"[COMMAND RECEIVED] {data}")

    return {
        "success": True,
        "received": data
    }


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):

    await websocket.accept()
    connected_clients.append(websocket)

    client = websocket.client
    print(f"[{datetime.now()}] Android connected: {client}")

    try:
        while True:
            message = await websocket.receive_text()

            print(f"[{datetime.now()}] Message received: {message}")

            # Echo message back to Android
            await websocket.send_text(message)

    except WebSocketDisconnect:
        print(f"[{datetime.now()}] Android disconnected")

    except Exception as e:
        print(f"[WebSocket ERROR] {e}")

    finally:
        if websocket in connected_clients:
            connected_clients.remove(websocket)


# Send a message to all connected clients
async def broadcast_message(message: str):
    for client in connected_clients.copy():
        try:
            await client.send_text(message)
        except Exception:
            if client in connected_clients:
                connected_clients.remove(client)
