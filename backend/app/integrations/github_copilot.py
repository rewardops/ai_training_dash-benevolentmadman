"""
GitHub Copilot API integration for AI-powered analytics
"""
import asyncio
import json
import logging
import aiohttp
import subprocess
import os
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class GitHubCopilotClient:
    """Client for GitHub Copilot API integration with multiple auth methods"""

    def __init__(self, github_token: Optional[str] = None):
        """
        Initialize GitHub Copilot client

        Args:
            github_token: GitHub personal access token with Copilot access
        """
        self.github_token = github_token or os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com/copilot"
        self.session = None
        self.authenticated = False

    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession()
        await self._authenticate()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()

    async def authenticate(self):
        """Authenticate with GitHub Copilot"""
        try:
            # Try to get token from environment
            if self.token:
                logger.info("Using GitHub token from environment")
                return True

            # Try to get token from GitHub CLI
            import subprocess
            result = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                self.token = result.stdout.strip()
                logger.info("Using GitHub token from gh CLI")
                return True

            # Try to get token from git config
            result = subprocess.run(['git', 'config', '--global', 'github.token'], capture_output=True, text=True)
            if result.returncode == 0 and result.stdout.strip():
                self.token = result.stdout.strip()
                logger.info("Using GitHub token from git config")
                return True

            logger.warning("No GitHub token found - GitHub Copilot integration not available")
            return False

        except Exception as e:
            logger.error("GitHub authentication failed: {}".format(str(e)))
            return False

    async def chat_completion(self, messages, **kwargs):
        """Chat completion using GitHub Copilot (with enhanced fallback)"""
        if not await self.authenticate():
            logger.info("GitHub Copilot not available, using enhanced mock responses")
            return await self._enhanced_mock_response(messages)

        headers = {
            "Authorization": "Bearer {}".format(self.token),
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
            "Content-Type": "application/json"
        }

        # Note: GitHub doesn't expose Copilot chat API directly
        # This is a placeholder for when/if they do
        # For now, we'll use enhanced mock responses

        logger.info("Direct GitHub Copilot API not available, using enhanced mock")
        return await self._enhanced_mock_response(messages)

    async def analyze_intent(self, query: str) -> Dict[str, Any]:
        """Analyze user query intent using GitHub Copilot (via VS Code bridge)"""
        try:
            # Try to connect to VS Code Copilot bridge
            bridge_url = "http://localhost:3001/copilot/analyze-intent"

            async with aiohttp.ClientSession() as session:
                payload = {"query": query}

                try:
                    async with session.post(bridge_url, json=payload, timeout=10) as response:
                        if response.status == 200:
                            result = await response.json()
                            logger.info("GitHub Copilot bridge analysis successful")
                            return result
                        else:
                            logger.warning("Copilot bridge returned status: {}".format(response.status))
                except aiohttp.ClientError as e:
                    logger.warning("Could not connect to Copilot bridge: {}".format(str(e)))
                    logger.info("To enable real Copilot integration, run: node /Users/alex/Documents/git_repos/ai_training_dash/vscode-copilot-bridge.js")

                # Fallback to enhanced mock analysis
                return await self._enhanced_mock_intent_analysis(query)

        except Exception as e:
            logger.error("Error in GitHub Copilot intent analysis: {}".format(str(e)))
            return await self._enhanced_mock_intent_analysis(query)

    async def generate_sql(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate SQL query using GitHub Copilot (via VS Code bridge)"""
        try:
            # Try to connect to VS Code Copilot bridge
            bridge_url = "http://localhost:3001/copilot/generate-sql"

            async with aiohttp.ClientSession() as session:
                payload = {"query": query, "context": context}

                try:
                    async with session.post(bridge_url, json=payload, timeout=10) as response:
                        if response.status == 200:
                            result = await response.json()
                            logger.info("GitHub Copilot bridge SQL generation successful")
                            return result
                        else:
                            logger.warning("Copilot bridge returned status: {}".format(response.status))
                except aiohttp.ClientError as e:
                    logger.warning("Could not connect to Copilot bridge: {}".format(str(e)))
                    logger.info("To enable real Copilot integration, run: node /Users/alex/Documents/git_repos/ai_training_dash/vscode-copilot-bridge.js")

                # Fallback to enhanced mock SQL generation
                return await self._enhanced_mock_sql_generation(query, context)

        except Exception as e:
            logger.error("Error in GitHub Copilot SQL generation: {}".format(str(e)))
            return await self._enhanced_mock_sql_generation(query, context)

    def _mock_chat_completion(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Return mock chat completion when GitHub Copilot is not available"""
        last_message = messages[-1].get("content", "") if messages else ""

        # Simple intent-based mock responses
        if "intent" in last_message.lower():
            mock_content = json.dumps({
                "intent": "merchant_performance",
                "entities": ["merchants", "revenue"],
                "time_period": "last_month",
                "metrics": ["total_sales", "order_count"],
                "complexity": "medium"
            })
        elif "sql" in last_message.lower():
            mock_content = """SELECT
    m.name as merchant_name,
    COUNT(o.id) as order_count,
    SUM(o.total_amount) as total_revenue
FROM merchants m
LEFT JOIN orders o ON m.id = o.merchant_id
WHERE o.created_at >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY m.id, m.name
ORDER BY total_revenue DESC
LIMIT 10;"""
        else:
            mock_content = "Mock response: GitHub Copilot integration would handle this request in production."

        return {
            "choices": [{
                "message": {
                    "role": "assistant",
                    "content": mock_content
                }
            }],
            "usage": {
                "prompt_tokens": 100,
                "completion_tokens": 50,
                "total_tokens": 150
            },
            "model": "mock-copilot"
        }

    async def _enhanced_mock_intent_analysis(self, query: str) -> Dict[str, Any]:
        """Enhanced mock intent analysis with realistic AI-like responses"""
        query_lower = query.lower()

        # Determine intent based on keywords
        if any(word in query_lower for word in ['merchant', 'seller', 'vendor', 'shop']):
            intent = 'merchant_performance'
            entities = ['merchant']
        elif any(word in query_lower for word in ['order', 'purchase', 'transaction']):
            intent = 'order_analysis'
            entities = ['order']
        elif any(word in query_lower for word in ['supplier', 'inventory', 'stock']):
            intent = 'supplier_analysis'
            entities = ['supplier']
        elif any(word in query_lower for word in ['trend', 'time', 'daily', 'monthly', 'weekly']):
            intent = 'time_series'
            entities = ['time']
        elif any(word in query_lower for word in ['compare', 'vs', 'versus', 'between']):
            intent = 'comparison'
            entities = ['comparison']
        elif any(word in query_lower for word in ['affiliate', 'referral', 'partner']):
            intent = 'affiliate_analysis'
            entities = ['affiliate']
        else:
            intent = 'general_query'
            entities = []

        return {
            "type": "intent_analyzed",
            "data": {
                "intent": intent,
                "entities": entities,
                "confidence": 0.85,
                "source": "enhanced_mock"
            }
        }

    async def _enhanced_mock_sql_generation(self, query: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Enhanced mock SQL generation with realistic queries"""
        intent = context.get("intent", "general_query")

        sql_templates = {
            "merchant_performance": """SELECT m.name, SUM(o.total_amount) as total_revenue, COUNT(o.id) as order_count
FROM merchants m
JOIN orders o ON m.id = o.merchant_id
WHERE o.created_at >= NOW() - INTERVAL '30 days'
GROUP BY m.id, m.name
ORDER BY total_revenue DESC
LIMIT 10;""",

            "order_analysis": """SELECT DATE_TRUNC('day', created_at) as order_date,
       COUNT(*) as order_count,
       SUM(total_amount) as daily_revenue
FROM orders
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY order_date
ORDER BY order_date;""",

            "supplier_analysis": """SELECT s.name, COUNT(oi.id) as items_sold, SUM(oi.quantity) as total_quantity
FROM suppliers s
JOIN order_items oi ON s.id = oi.supplier_id
JOIN orders o ON oi.order_id = o.id
WHERE o.created_at >= NOW() - INTERVAL '30 days'
GROUP BY s.id, s.name
ORDER BY items_sold DESC;""",

            "time_series": """SELECT DATE_TRUNC('week', created_at) as week,
       COUNT(*) as order_count,
       AVG(total_amount) as avg_order_value
FROM orders
WHERE created_at >= NOW() - INTERVAL '90 days'
GROUP BY week
ORDER BY week;""",

            "affiliate_analysis": """SELECT
    CASE WHEN affiliate_id IS NOT NULL THEN 'Affiliate' ELSE 'Standard' END as order_type,
    COUNT(*) as order_count,
    SUM(total_amount) as total_revenue,
    AVG(total_amount) as avg_order_value
FROM orders
WHERE created_at >= NOW() - INTERVAL '30 days'
GROUP BY (affiliate_id IS NOT NULL);"""
        }

        sql = sql_templates.get(intent, "SELECT COUNT(*) as total_orders FROM orders;")
        explanation = "Enhanced mock SQL generated for {} query: {}".format(intent, query)

        return {
            "type": "sql_generated",
            "data": {
                "sql": sql,
                "explanation": explanation,
                "source": "enhanced_mock"
            }
        }
