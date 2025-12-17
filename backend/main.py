import uuid
import json
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from contextlib import asynccontextmanager

from database import get_db, init_db, SessionLocal
from models import Question, Room
from game_manager import connection_manager, game_manager


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    print("Database initialized")
    yield
    # Shutdown
    print("Shutting down...")


app = FastAPI(
    title="Quiz 1v1 API",
    description="Real-time 1v1 Quiz Battle Platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend)
app.mount("/static", StaticFiles(directory="../frontend"), name="static")


# REST API Endpoints
@app.get("/")
async def root():
    return FileResponse("../frontend/index.html")


@app.get("/api/health")
async def health_check():
    return {"status": "OK", "message": "Quiz server is running"}


@app.get("/api/questions/count")
async def get_question_count(db: Session = Depends(get_db)):
    count = db.query(Question).count()
    return {"count": count}


@app.get("/api/rooms/active")
async def get_active_rooms(db: Session = Depends(get_db)):
    count = db.query(Room).filter(Room.status != "finished").count()
    return {"activeRooms": count}


# WebSocket Endpoint
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    socket_id = str(uuid.uuid4())
    await connection_manager.connect(websocket, socket_id)
    
    # Create a new database session for this connection
    db = SessionLocal()
    
    try:
        # Send connection confirmation
        await websocket.send_json({
            "event": "connected",
            "data": {"socketId": socket_id}
        })
        
        while True:
            # Receive message
            data = await websocket.receive_json()
            event = data.get("event")
            payload = data.get("data", {})
            
            # Handle different events
            if event == "create_room":
                await game_manager.create_room(
                    db, socket_id, payload.get("playerName", "Player")
                )
            
            elif event == "join_room":
                await game_manager.join_room(
                    db, socket_id,
                    payload.get("roomCode"),
                    payload.get("playerName", "Player")
                )
            
            elif event == "submit_answer":
                await game_manager.submit_answer(
                    db, socket_id,
                    payload.get("roomCode"),
                    payload.get("answer"),
                    payload.get("timeSpent", 0)
                )
    
    except WebSocketDisconnect:
        await game_manager.handle_disconnect(db, socket_id)
    except Exception as e:
        print(f"WebSocket error: {e}")
        await game_manager.handle_disconnect(db, socket_id)
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)