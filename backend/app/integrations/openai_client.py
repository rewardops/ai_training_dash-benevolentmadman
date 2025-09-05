"""
OpenAI API integration for AI-powered analytics
"""
import json
import logging
import os
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)

class OpenAIClient:
    """Client for OpenAI API integration"""

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize OpenAI client

        Args:
            api_key: OpenAI API key (or set OPENAI_API_KEY environment variable)
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("No OpenAI API key provided. Using mock mode.")
            self.use_mock = True
        else:
            self.use_mock = False

        # Only import and initialize if we have a real key
        if not self.use_mock:
            try:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key)
            except ImportError:
                logger.error("OpenAI package not installed. Run: pip install openai")
                self.use_mock = True

    def chat_completion(self, messages: List[Dict[str, str]], model: str = "gpt-4o-mini") -> Dict[str, Any]:
        """
        Send chat completion request to OpenAI

        Args:
            messages: List of message dictionaries with 'role' and 'content'
            model: Model to use (gpt-4o-mini, gpt-4, gpt-3.5-turbo, etc.)

        Returns:
            Response from OpenAI API
        """
        if self.use_mock:
            return self._mock_response(messages[-1]["content"])

        try:
            response = self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=0.1,
                max_tokens=2000
            )

            return {
                "choices": [{
                    "message": {
                        "content": response.choices[0].message.content
                    }
                }]
            }
        except Exception as e:
            logger.error("Error calling OpenAI API: {}".format(e))
            return self._mock_response(messages[-1]["content"])

    def _mock_response(self, query: str) -> Dict[str, Any]:
        """Generate mock response for development"""
        if "intent" in query.lower() or "analyze" in query.lower():
            mock_intent = {
                "intent": "merchant_performance",
                "entities": ["merchants", "orders"],
                "metrics": ["revenue", "count"],
                "time_range": "last_30_days",
                "grouping": "merchant"
            }
            return {
                "choices": [{
                    "message": {
                        "content": json.dumps(mock_intent)
                    }
                }]
            }

        if "sql" in query.lower():
            mock_sql = """
            SELECT
                m.name as merchant_name,
                SUM(o.total_amount) as total_revenue,
                COUNT(o.id) as order_count
            FROM merchants m
            JOIN orders o ON m.id = o.merchant_id
            WHERE o.created_at >= NOW() - INTERVAL '30 days'
            GROUP BY m.id, m.name
            ORDER BY total_revenue DESC
            LIMIT 10;
            """
            return {
                "choices": [{
                    "message": {
                        "content": mock_sql.strip()
                    }
                }]
            }

        return {
            "choices": [{
                "message": {
                    "content": "Mock response for: {}".format(query)
                }
            }]
        }

    def analyze_intent(self, query: str) -> Dict[str, Any]:
        """Analyze user query intent using OpenAI"""
        messages = [
            {
                "role": "system",
                "content": """You are an analytics assistant. Analyze the user's query and determine:
1. Intent category (merchant_performance, order_analysis, product_insights, time_series, etc.)
2. Required data entities (merchants, orders, products, customers, etc.)
3. Metrics needed (revenue, count, averages, etc.)
4. Time range if specified
5. Grouping/filtering requirements

Respond with a JSON object containing these classifications."""
            },
            {
                "role": "user",
                "content": "Analyze this analytics query: {}".format(query)
            }
        ]

        response = self.chat_completion(messages)
        content = response.get("choices", [{}])[0].get("message", {}).get("content", "{}")

        try:
            return json.loads(content)
        except json.JSONDecodeError:
            # Fallback to mock if JSON parsing fails
            return {
                "intent": "general_query",
                "entities": ["orders"],
                "metrics": ["count"],
                "time_range": "all_time",
                "grouping": "none"
            }

    def generate_sql(self, intent_analysis: Dict[str, Any], query: str) -> str:
        """Generate SQL query using OpenAI based on intent analysis"""
        messages = [
            {
                "role": "system",
                "content": """You are a SQL expert for an e-commerce analytics database.

Database schema:
- orders: id, merchant_id, customer_id, total_amount, created_at, status
- order_items: id, order_id, product_id, quantity, unit_price
- merchants: id, name, category, created_at
- products: id, name, category, price
- customers: id, email, created_at

Generate efficient PostgreSQL queries. Always include proper JOINs and WHERE clauses.
Return only the SQL query, no explanation."""
            },
            {
                "role": "user",
                "content": "Intent analysis: {}\n\nUser query: {}\n\nGenerate SQL:".format(
                    json.dumps(intent_analysis), query
                )
            }
        ]

        response = self.chat_completion(messages)
        return response.get("choices", [{}])[0].get("message", {}).get("content", "")
