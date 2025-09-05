"""
FastAPI application for AI Analytics Dashboard
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Create FastAPI app instance
app = FastAPI(
    title="AI Analytics Dashboard",
    description="Analytics dashboard with ReAct AI agent integration",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ai-analytics-dashboard"}

@app.get("/api/merchants")
async def get_merchants():
    """Get merchants endpoint - placeholder"""
    return {"merchants": []}

@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics - placeholder"""
    return {"stats": {}}

@app.post("/api/query")
async def query_analytics():
    """Analytics query endpoint - placeholder"""
    return {"results": []}

@app.websocket("/ws")
async def websocket_endpoint(websocket):
    """WebSocket endpoint for real-time communication"""
    await websocket.accept()

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            # Simple echo response for basic functionality
            message_type = data.get("type", "UNKNOWN")

            if message_type == "CONNECTION":
                # Send connection acknowledgment
                await websocket.send_json({
                    "type": "CONNECTION_ACK",
                    "data": {
                        "client_id": data.get("data", {}).get("client_id", "unknown"),
                        "status": "connected"
                    }
                })
            elif message_type == "QUERY":
                # Send status update first
                await websocket.send_json({
                    "type": "STATUS_UPDATE",
                    "data": {
                        "status": "processing",
                        "request_id": data.get("data", {}).get("request_id")
                    }
                })

                # Then send final response
                await websocket.send_json({
                    "type": "SUCCESS",
                    "data": {
                        "request_id": data.get("data", {}).get("request_id"),
                        "results": {"placeholder": "query processed"}
                    }
                })
            else:
                # Send error for invalid message types
                await websocket.send_json({
                    "type": "ERROR",
                    "data": {
                        "error": f"Invalid message type: {message_type}"
                    }
                })

    except Exception as e:
        # Connection closed or error occurred
        print(f"WebSocket connection error: {e}")
    finally:
        # Ensure connection is closed
        try:
            await websocket.close()
        except:
            pass

# Default export for tests
__all__ = ["app"]
