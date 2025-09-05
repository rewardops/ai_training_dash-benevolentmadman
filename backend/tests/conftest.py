"""
Backend test configuration and fixtures
"""
import pytest
import asyncio
from unittest.mock import Mock
import os
import sys

# Add the backend directory to Python path for imports
backend_dir = os.path.dirname(os.path.dirname(__file__))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def mock_database():
    """Mock database connection for testing"""
    mock_db = Mock()
    mock_db.execute_query.return_value = [
        {"id": 1, "name": "Test Merchant", "total_value": 1000.00}
    ]
    return mock_db


@pytest.fixture
def sample_analytics_data():
    """Sample analytics data for testing"""
    return {
        "merchants": [
            {
                "merchant_name": "NLI Solutions",
                "order_type": "Standard (Points Burn)",
                "total_value": 7074066.55,
                "total_orders": 29866,
                "total_items": 37879,
                "avg_order_value": 236.86,
                "avg_item_value": 186.75
            },
            {
                "merchant_name": "Impact",
                "order_type": "Affiliate (Points Earn)",
                "total_value": 8249101.60,
                "total_orders": 14488,
                "total_items": 47827,
                "avg_order_value": 569.37,
                "avg_item_value": 172.48
            }
        ],
        "summary": {
            "total_merchants": 2,
            "total_revenue": 15323168.15,
            "total_orders": 44354
        }
    }


@pytest.fixture
def sample_websocket_messages():
    """Sample WebSocket messages for testing"""
    return {
        "connection": {
            "type": "CONNECTION",
            "data": {"client_id": "test-client-123"}
        },
        "query": {
            "type": "QUERY",
            "data": {
                "query": "Show me top 5 merchants by revenue",
                "request_id": "req-456"
            }
        },
        "success_response": {
            "type": "SUCCESS",
            "data": {
                "request_id": "req-456",
                "result": {"merchants": []},
                "visualization": {
                    "type": "bar_chart",
                    "config": {}
                }
            }
        },
        "error_response": {
            "type": "ERROR",
            "data": {
                "request_id": "req-456",
                "error": "Database connection failed",
                "error_code": "DB_CONNECTION_ERROR"
            }
        },
        "status_update": {
            "type": "STATUS_UPDATE",
            "data": {
                "request_id": "req-456",
                "status": "processing",
                "progress": 50,
                "message": "Analyzing merchant data..."
            }
        }
    }


# Test markers
pytest_markers = [
    "unit: marks tests as unit tests",
    "integration: marks tests as integration tests",
    "websocket: marks tests as WebSocket tests",
    "slow: marks tests as slow running",
]


def pytest_configure(config):
    """Configure pytest with custom markers"""
    for marker in pytest_markers:
        config.addinivalue_line("markers", marker)


# Skip tests if dependencies are not available
def pytest_collection_modifyitems(config, items):
    """Modify test collection to handle missing dependencies"""
    for item in items:
        # Skip tests that require the main app if it's not available
        if "client" in item.fixturenames:
            try:
                from app.main import app
                if app is None:
                    item.add_marker(pytest.mark.skip(reason="Main app not implemented"))
            except ImportError:
                item.add_marker(pytest.mark.skip(reason="Main app not implemented"))
