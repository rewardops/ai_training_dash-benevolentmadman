"""
WebSocket handler for real-time communication
"""
from app.agents.react_agent import ReActAgent

class WebSocketHandler:
    """Handle WebSocket connections and messages"""

    def __init__(self, react_agent=None):
        """Initialize WebSocket handler"""
        self.react_agent = react_agent or ReActAgent()
        self.connections = []
        self.initialized = True

    async def handle_connection(self, websocket):
        """Handle new WebSocket connection"""
        self.connections.append(websocket)
        return {"status": "connected", "connection_id": len(self.connections)}

    async def handle_message(self, websocket, message):
        """Handle incoming WebSocket message"""
        message_type = message.get("type")

        if message_type == "QUERY":
            # Send status update first
            await websocket.send_json({
                "type": "STATUS_UPDATE",
                "data": {
                    "status": "processing",
                    "request_id": message.get("data", {}).get("request_id")
                }
            })

            # Process query with ReAct agent
            query_data = message.get("data", {})
            query_text = query_data.get("query", "")

            try:
                response = await self.react_agent.process_query(query_text)

                # Send success response with proper structure
                await websocket.send_json({
                    "type": "SUCCESS",
                    "data": {
                        "query": query_text,
                        "request_id": query_data.get("request_id"),
                        "results": response.get("results", []),
                        "sql_query": response.get("sql_query", ""),
                        "reasoning": response.get("reasoning", []),
                        "status": response.get("status", "success"),
                        "visualization": response.get("visualization", {}),
                        "merchants": response.get("results", [])  # For backward compatibility
                    }
                })
            except Exception as e:
                # Send error response
                await websocket.send_json({
                    "type": "ERROR",
                    "data": {
                        "request_id": query_data.get("request_id"),
                        "error": str(e)
                    }
                })

        elif message_type == "CONNECTION":
            # Handle connection message
            client_id = message.get("data", {}).get("client_id", "unknown")
            connection_result = await self.handle_connection(websocket)

            await websocket.send_json({
                "type": "CONNECTION_ACK",
                "data": {
                    "client_id": client_id,
                    "status": "connected",
                    "connection_id": connection_result.get("connection_id")
                }
            })

        else:
            # Unknown message type
            await websocket.send_json({
                "type": "ERROR",
                "data": {
                    "error": "Unknown message type: {}".format(message_type)
                }
            })

        return {"status": "message_processed", "type": message_type}

    async def broadcast(self, message):
        """Broadcast message to all connections"""
        # Placeholder implementation
        return {"broadcasted": True, "connections": len(self.connections)}

    async def disconnect(self, websocket):
        """Handle WebSocket disconnection"""
        if websocket in self.connections:
            self.connections.remove(websocket)
        return {"status": "disconnected"}
