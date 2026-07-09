import json
from fastapi import APIRouter, WebSocket

from app.ai.yolo import detect_base64_image

router = APIRouter()

@router.websocket("/ws")
async def websocket_yolo(websocket: WebSocket):
    if websocket.session.get("logged_in") is not True:
        await websocket.close(code=1008)
        return

    await websocket.accept()

    try:
        while True:
            data = await websocket.receive_text()
            result = detect_base64_image(data)
            await websocket.send_text(json.dumps(result))

    except Exception as e:
        print("WebSocket closed:", e)
