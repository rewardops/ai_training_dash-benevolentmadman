"""
Model Context Protocol (MCP) PostgreSQL client for database queries
"""
import asyncio
import asyncpg
import logging
from typing import Dict, List, Any, Optional
from contextlib import asynccontextmanager

logger = logging.getLogger(__name__)

class MCPPostgresClient:
    """MCP client for PostgreSQL database operations"""

    def __init__(self, connection_string: Optional[str] = None):
        """Initialize MCP PostgreSQL client"""
        self.connection_string = connection_string or "postgresql://user:password@localhost:5432/pangea"
        self.pool: Optional[asyncpg.Pool] = None
        self.connected = False
        self.initialized = True

    async def connect(self) -> bool:
        """Connect to PostgreSQL database"""
        try:
            self.pool = await asyncpg.create_pool(
                self.connection_string,
                min_size=1,
                max_size=10,
                command_timeout=60
            )
            self.connected = True
            logger.info("Successfully connected to PostgreSQL database")
            return True
        except Exception as e:
            logger.error("Failed to connect to PostgreSQL database: %s", str(e))
            self.connected = False
            return False

    async def execute_query(self, query: str, params: Optional[List] = None) -> Dict[str, Any]:
        """Execute SQL query via MCP"""
        if not self.connected or not self.pool:
            await self.connect()

        if not self.connected:
            return {
                "query": query,
                "results": [],
                "status": "error",
                "error": "Database connection failed",
                "rows_affected": 0
            }

        try:
            async with self.pool.acquire() as connection:
                if params:
                    rows = await connection.fetch(query, *params)
                else:
                    rows = await connection.fetch(query)

                # Convert rows to list of dictionaries
                results = [dict(row) for row in rows]

                logger.info("Query executed successfully, returned %d rows", len(results))
                return {
                    "query": query,
                    "results": results,
                    "status": "success",
                    "rows_affected": len(results)
                }

        except Exception as e:
            logger.error("Query execution failed: %s", str(e))
            return {
                "query": query,
                "results": [],
                "status": "error",
                "error": str(e),
                "rows_affected": 0
            }

    async def execute_query_for_agent(self, sql_query: str) -> List[Dict[str, Any]]:
        """Execute query specifically for ReAct agent, returning just results"""
        result = await self.execute_query(sql_query)

        if result["status"] == "error":
            raise Exception(result["error"])

        return result["results"]

    async def get_schema_info(self) -> Dict[str, List[str]]:
        """Get database schema information for the agent"""
        schema_query = """
        SELECT
            table_name,
            column_name,
            data_type,
            is_nullable
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position;
        """

        result = await self.execute_query(schema_query)
        if result["status"] == "error":
            return {}

        schema = {}
        for row in result["results"]:
            table = row["table_name"]
            if table not in schema:
                schema[table] = []

            column_info = "%s (%s%s)" % (
                row["column_name"],
                row["data_type"],
                " NOT NULL" if row["is_nullable"] == "NO" else ""
            )
            schema[table].append(column_info)

        return schema

    async def test_connection(self) -> bool:
        """Test database connection"""
        try:
            result = await self.execute_query("SELECT 1 as test")
            return result["status"] == "success"
        except Exception:
            return False

    async def disconnect(self) -> bool:
        """Disconnect from database"""
        try:
            if self.pool:
                await self.pool.close()
            self.connected = False
            logger.info("Disconnected from PostgreSQL database")
            return True
        except Exception as e:
            logger.error("Error during disconnect: %s", str(e))
            return False

    def is_connected(self) -> bool:
        """Check if client is connected"""
        return self.connected and self.pool is not None

    @asynccontextmanager
    async def get_connection(self):
        """Context manager for getting a database connection"""
        if not self.connected or not self.pool:
            await self.connect()

        if not self.connected:
            raise Exception("Cannot establish database connection")

        async with self.pool.acquire() as connection:
            yield connection
