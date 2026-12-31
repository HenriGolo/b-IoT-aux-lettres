import json
import base64
import io
import asyncio

from PIL import Image
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from datetime import datetime

from main import BIoT

# Run : uvicorn connectionServer:app --host 0.0.0.0 --port 8000

app = FastAPI(title="Test Server")

biot = BIoT()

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



def capture_preview():
    """Capture and analyse a photo, then encode it in Base64."""

    # Capture photo
    # path = biot.take_photo()
    path = "Schema.png"

    # Analyse photo
    classes = biot.analyse_photo(path)

    # Convert image to Base64
    with Image.open(path) as image:
        buffer = io.BytesIO()
        image.save(buffer, format="JPEG")

    image_base64 = base64.b64encode(
        buffer.getvalue()
    ).decode("utf-8")

    return {
        "success": True,
        "command": "refresh_preview",
        "image": image_base64,
        "text": ", ".join(classes) if classes else "No class detected"
    }
    
    


# WebSocket endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)

    print("[WebSocket] Android connected")

    try:
        while True:
            message = await websocket.receive_text()
            data = json.loads(message)

            if data.get("command") == "refresh_preview":

                print("[WebSocket] Refreshing preview...")

                try:
                    response = await asyncio.to_thread(capture_preview)
                    await websocket.send_json(response)

                except Exception as e:
                    print(f"[Preview Error] {e}")

                    await websocket.send_json({
                        "success": False,
                        "command": "refresh_preview",
                        "error": str(e)
                    })

    except WebSocketDisconnect:
        print("[WebSocket] Android disconnected")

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
