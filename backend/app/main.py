"""
FastAPI application for AI Analytics Dashboard
"""
import asyncio
import logging
import sys
import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Dict, Any, Optional
import json

# Add the backend directory to the Python path
backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if backend_dir not in sys.path:
    sys.path.append(backend_dir)

from app.agents.react_agent import ReActAgent
from app.websocket.handler import WebSocketHandler
from app.websocket.message_types import MessageType, WSMessage

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create FastAPI app instance
app = FastAPI(
    title="AI Analytics Dashboard",
    description="Analytics dashboard with ReAct AI agent integration",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3002"],  # React dev server on both ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize ReAct agent with GitHub Copilot if available
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

github_token = os.getenv("GITHUB_TOKEN")
openai_key = os.getenv("OPENAI_API_KEY")

# Check if we're in a VS Code environment with Copilot access
vscode_copilot = os.getenv("VSCODE_GITHUB_COPILOT_ENABLED") == "true"

use_real_ai = bool(github_token or openai_key or vscode_copilot)

if github_token:
    logger.info("GitHub token found - enabling GitHub Copilot integration")
elif vscode_copilot:
    logger.info("VS Code Copilot environment detected - enabling integration")
elif openai_key:
    logger.info("OpenAI API key found - enabling OpenAI integration")
else:
    logger.info("No AI credentials found - using mock mode for development")

react_agent = ReActAgent(use_real_ai=use_real_ai)

# Initialize WebSocket handler
ws_handler = WebSocketHandler()

# Request models
class QueryRequest(BaseModel):
    query: str
    request_id: Optional[str] = None

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "ai-analytics-dashboard"}

@app.get("/api/merchants")
async def get_merchants():
    """Get merchants endpoint"""
    # Sample merchant data for testing
    return {
        "merchants": [
            {"id": 1, "name": "TechStore Inc", "total_orders": 234, "revenue": 45670.50},
            {"id": 2, "name": "Fashion Hub", "total_orders": 189, "revenue": 32140.75},
            {"id": 3, "name": "Book World", "total_orders": 156, "revenue": 18920.25}
        ]
    }

@app.get("/api/merchants/top")
async def get_top_merchants():
    """Get top performing merchants"""
    return {
        "top_merchants": [
            {"name": "TechStore Inc", "revenue": 45670.50, "growth": 15.3},
            {"name": "Fashion Hub", "revenue": 32140.75, "growth": 8.7}
        ]
    }

@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    return {
        "total_orders": 1234,
        "total_revenue": 125678.90,
        "active_merchants": 45,
        "avg_order_value": 102.45,
        "growth_rate": 12.5
    }

@app.post("/api/query")
async def query_analytics(request: QueryRequest):
    """Analytics query endpoint using ReAct agent"""
    try:
        logger.info("Processing analytics query: %s", request.query)

        # Process query with ReAct agent - wrap in additional try-catch
        try:
            result = await react_agent.process_query(request.query)
        except Exception as agent_error:
            logger.error("ReAct agent error: %s", str(agent_error))
            # Return a structured error response instead of crashing
            return {
                "request_id": request.request_id,
                "query": request.query,
                "results": [],
                "visualization": None,
                "sql_query": None,
                "reasoning": [f"Agent processing failed: {str(agent_error)}"],
                "status": "error",
                "error": str(agent_error)
            }

        if result.get("status") == "error":
            logger.warning("Query returned error status: %s", result.get("error"))
            return {
                "request_id": request.request_id,
                "query": request.query,
                "results": [],
                "visualization": None,
                "sql_query": result.get("sql_query"),
                "reasoning": result.get("reasoning", []),
                "status": "error",
                "error": result.get("error", "Query processing failed")
            }

        return {
            "request_id": request.request_id,
            "query": request.query,
            "results": result.get("results", []),
            "visualization": result.get("visualization"),
            "sql_query": result.get("sql_query"),
            "reasoning": result.get("reasoning", []),
            "status": "success"
        }

    except Exception as e:
        logger.error("Query processing failed: %s", str(e))
        # Don't raise HTTPException, return structured error response
        return {
            "request_id": getattr(request, 'request_id', None),
            "query": getattr(request, 'query', ''),
            "results": [],
            "visualization": None,
            "sql_query": None,
            "reasoning": [f"API error: {str(e)}"],
            "status": "error",
            "error": str(e)
        }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time communication"""
    await websocket.accept()
    logger.info("WebSocket connection established")

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()
            logger.info("Received WebSocket message: %s", data.get("type", "UNKNOWN"))

            try:
                # Handle the message directly without WSMessage wrapper
                response = await ws_handler.handle_message(websocket, data)

                # Send success response if needed
                if response.get("status") == "message_processed":
                    logger.info("Message processed successfully: %s", response.get("type"))

            except Exception as e:
                logger.error("Message handling error: %s", str(e))
                # Send error response
                error_response = {
                    "type": "ERROR",
                    "data": {
                        "error": str(e),
                        "request_id": data.get("data", {}).get("request_id")
                    }
                }
                await websocket.send_json(error_response)

    except WebSocketDisconnect:
        logger.info("WebSocket connection closed by client")
    except Exception as e:
        logger.error("WebSocket connection error: %s", str(e))
    finally:
        # Ensure connection is closed
        try:
            await websocket.close()
        except:
            pass

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    logger.info("Starting AI Analytics Dashboard")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("Shutting down AI Analytics Dashboard")

# Default export for tests
__all__ = ["app"]
