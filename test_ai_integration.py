#!/usr/bin/env python3
"""
Quick test script to verify our AI integration setup
"""
import asyncio
import os
import sys

# Add the backend to path
sys.path.append('/Users/alex/Documents/git_repos/ai_training_dash/backend')

from app.integrations.openai_client import OpenAIClient

async def test_ai_integration():
    """Test our AI integration with mock mode"""
    print("Testing AI Integration...")

    # Test with mock mode (no API key)
    client = OpenAIClient()

    print("\n1. Testing Intent Analysis (Mock Mode):")
    intent_result = await client.analyze_intent("Show me top selling merchants")
    print(f"   Result: {intent_result}")

    print("\n2. Testing SQL Generation (Mock Mode):")
    sql_result = await client.generate_sql("Show me top selling merchants", {"intent": "merchant_performance"})
    print(f"   Result: {sql_result}")

    # Test with a fake API key to check error handling
    print("\n3. Testing Error Handling:")
    try:
        real_client = OpenAIClient(api_key="sk-fake-key")
        real_client.use_mock_mode = False  # Force real mode
        result = await real_client.analyze_intent("test query")
        print(f"   Unexpected success: {result}")
    except Exception as e:
        print(f"   Expected error caught: {str(e)[:100]}...")

    print("\nAI Integration test completed!")

if __name__ == "__main__":
    asyncio.run(test_ai_integration())
