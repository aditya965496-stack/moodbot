import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import json

from emotion_engine import EmotionEngine
from behavior_engine import BehaviorEngine
from state_fusion import StateFusionEngine
from adaptation_engine import AdaptationEngine

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

emotion_engine = EmotionEngine()
behavior_engine = BehaviorEngine()
state_fusion = StateFusionEngine()
adaptation_engine = AdaptationEngine()

# Global state for frontend
current_session_state = {
    "state": "Neutral",
    "emotion_data": {},
    "behavior_data": {}
}

active_connections = []

@app.on_event("startup")
async def startup_event():
    emotion_engine.start()
    behavior_engine.start()
    asyncio.create_task(fusion_loop())

@app.on_event("shutdown")
async def shutdown_event():
    emotion_engine.stop()
    behavior_engine.stop()

async def fusion_loop():
    global current_session_state
    while True:
        try:
            emotion_data = emotion_engine.get_latest_state()
            behavior_data = behavior_engine.get_and_reset_metrics()
            
            changed, new_state = state_fusion.update_state(emotion_data, behavior_data)
            
            current_session_state = {
                "state": new_state,
                "emotion_data": emotion_data,
                "behavior_data": behavior_data
            }
            
            if changed:
                adaptation_engine.trigger_adaptation(new_state)
                
            await broadcast_state()
        except Exception as e:
            print(f"Fusion loop error: {e}")
            
        await asyncio.sleep(5)  # Run fusion every 5 seconds (matching emotion inference freq)

async def broadcast_state():
    message = json.dumps(current_session_state)
    for connection in active_connections:
        try:
            await connection.send_text(message)
        except Exception:
            active_connections.remove(connection)

@app.websocket("/ws/state")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)
    try:
        # Send initial state immediately
        await websocket.send_text(json.dumps(current_session_state))
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
