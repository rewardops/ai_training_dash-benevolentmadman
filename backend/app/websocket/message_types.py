"""
WebSocket message types and validation
"""
from enum import Enum
from typing import Dict, Any

class MessageType(Enum):
    """WebSocket message types"""
    QUERY = "QUERY"
    RESPONSE = "RESPONSE"
    ERROR = "ERROR"
    STATUS_UPDATE = "STATUS_UPDATE"
    CONNECTION = "CONNECTION"
    CONNECTION_ACK = "CONNECTION_ACK"
    SUCCESS = "SUCCESS"

class WSMessage:
    """WebSocket message structure"""

    def __init__(self, message_type: MessageType, data: Dict[str, Any], message_id: str = None):
        self.type = message_type.value if isinstance(message_type, MessageType) else message_type
        self.data = data
        self.message_id = message_id or "default_id"

    def to_dict(self):
        """Convert message to dictionary"""
        return {
            "type": self.type.value,
            "data": self.data,
            "message_id": self.message_id
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create message from dictionary"""
        try:
            message_type = MessageType(data.get("type"))
            return cls(
                message_type=message_type,
                data=data.get("data", {}),
                message_id=data.get("message_id")
            )
        except ValueError as e:
            raise ValidationError(f"Invalid message type: {e}")

    @classmethod
    def parse(cls, data: Dict[str, Any]):
        """Parse message from dictionary - alias for from_dict"""
        return cls.from_dict(data)

class ValidationError(Exception):
    """Custom validation error"""
    pass
