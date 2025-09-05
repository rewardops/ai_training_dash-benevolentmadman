"""
Test suite for FastAPI main application
Tests basic connectivity and core functionality
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock, patch
import json

# This will fail initially since we haven't created main.py yet
try:
    from app.main import app
except ImportError:
    app = None


class TestMainApplication:
    """Test main FastAPI application setup and basic endpoints"""

    @pytest.fixture
    def client(self):
        """Create test client for FastAPI app"""
        if app is None:
            pytest.skip("Main app not yet implemented")
        return TestClient(app)

    def test_app_creation(self):
        """Test that the FastAPI app can be created"""
        assert app is not None, "FastAPI app should be created"
        assert hasattr(app, 'routes'), "App should have routes attribute"

    def test_health_check_endpoint(self, client):
        """Test basic health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy", "service": "ai-analytics-dashboard"}

    def test_cors_enabled(self, client):
        """Test that CORS is properly configured"""
        response = client.options("/health")
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers

    def test_websocket_endpoint_exists(self, client):
        """Test that WebSocket endpoint is available"""
        # This will fail initially - we haven't implemented WebSocket yet
        with client.websocket_connect("/ws") as websocket:
            assert websocket is not None


class TestAnalyticsEndpoints:
    """Test analytics-related API endpoints"""

    @pytest.fixture
    def client(self):
        if app is None:
            pytest.skip("Main app not yet implemented")
        return TestClient(app)

    def test_query_endpoint_exists(self, client):
        """Test that the main query endpoint exists"""
        # This will fail initially
        response = client.post("/api/query", json={"query": "test query"})
        assert response.status_code in [200, 422]  # 422 for validation errors is acceptable

    def test_merchants_endpoint(self, client):
        """Test merchants analytics endpoint"""
        response = client.get("/api/merchants/top")
        assert response.status_code == 200
        data = response.json()
        assert "merchants" in data
        assert isinstance(data["merchants"], list)

    def test_dashboard_stats_endpoint(self, client):
        """Test dashboard statistics endpoint"""
        response = client.get("/api/dashboard/stats")
        assert response.status_code == 200
        data = response.json()
        assert "total_orders" in data
        assert "total_revenue" in data
        assert "active_merchants" in data


class TestReActAgent:
    """Test ReAct Agent functionality"""

    @pytest.fixture
    def mock_langgraph_agent(self):
        """Mock LangGraph agent for testing"""
        with patch('app.agents.react_agent.ReActAgent') as mock:
            yield mock

    def test_agent_initialization(self, mock_langgraph_agent):
        """Test that ReAct agent can be initialized"""
        # This will fail until we implement the agent
        from app.agents.react_agent import ReActAgent

        agent = ReActAgent()
        assert agent is not None
        assert hasattr(agent, 'process_query')

    def test_agent_query_processing(self, mock_langgraph_agent):
        """Test agent query processing with mock"""
        from app.agents.react_agent import ReActAgent

        mock_instance = Mock()
        mock_instance.process_query.return_value = {
            "type": "SUCCESS",
            "data": {"result": "test result"},
            "visualization": None
        }
        mock_langgraph_agent.return_value = mock_instance

        agent = ReActAgent()
        result = agent.process_query("Show me top merchants")

        assert result["type"] == "SUCCESS"
        assert "data" in result

    def test_agent_error_handling(self, mock_langgraph_agent):
        """Test agent error handling"""
        from app.agents.react_agent import ReActAgent

        mock_instance = Mock()
        mock_instance.process_query.side_effect = Exception("Database connection failed")
        mock_langgraph_agent.return_value = mock_instance

        agent = ReActAgent()
        result = agent.process_query("invalid query")

        assert result["type"] == "ERROR"
        assert "error" in result


class TestMCPIntegration:
    """Test Model Context Protocol integration"""

    @pytest.fixture
    def mock_mcp_client(self):
        """Mock MCP client for testing"""
        with patch('app.mcp.postgres_client.MCPPostgresClient') as mock:
            yield mock

    def test_mcp_client_initialization(self, mock_mcp_client):
        """Test MCP client can be initialized"""
        # This will fail until we implement MCP integration
        from app.mcp.postgres_client import MCPPostgresClient

        client = MCPPostgresClient()
        assert client is not None
        assert hasattr(client, 'execute_query')

    def test_mcp_query_execution(self, mock_mcp_client):
        """Test MCP query execution"""
        from app.mcp.postgres_client import MCPPostgresClient

        mock_instance = Mock()
        mock_instance.execute_query.return_value = [
            {"merchant_name": "Test Merchant", "total_value": 1000.00}
        ]
        mock_mcp_client.return_value = mock_instance

        client = MCPPostgresClient()
        result = client.execute_query("SELECT * FROM merchants LIMIT 1")

        assert len(result) == 1
        assert result[0]["merchant_name"] == "Test Merchant"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
