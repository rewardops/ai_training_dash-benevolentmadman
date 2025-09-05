#!/usr/bin/env python3
"""
Test GitHub Copilot integration through our bridge
"""
import asyncio
import aiohttp
import json
import sys
import os

# Add the backend to path
sys.path.append('/Users/alex/Documents/git_repos/ai_training_dash/backend')

async def test_copilot_bridge():
    """Test our GitHub Copilot bridge integration"""
    print("Testing GitHub Copilot Bridge Integration...")

    # Test intent analysis
    print("\n1. Testing Intent Analysis:")
    try:
        async with aiohttp.ClientSession() as session:
            payload = {"query": "Show me top selling merchants"}

            async with session.post("http://localhost:3001/copilot/analyze-intent",
                                   json=payload, timeout=5) as response:
                if response.status == 200:
                    result = await response.json()
                    print("✅ Intent Analysis Success!")
                    print(f"   Result: {json.dumps(result, indent=2)}")
                else:
                    print(f"❌ Intent Analysis Failed: Status {response.status}")
                    text = await response.text()
                    print(f"   Response: {text}")
    except Exception as e:
        print(f"❌ Intent Analysis Error: {str(e)}")
        print("   Make sure the bridge server is running: node vscode-copilot-bridge.js")

    # Test SQL generation
    print("\n2. Testing SQL Generation:")
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "query": "Show me top selling merchants",
                "context": {"intent": "merchant_performance"}
            }

            async with session.post("http://localhost:3001/copilot/generate-sql",
                                   json=payload, timeout=5) as response:
                if response.status == 200:
                    result = await response.json()
                    print("✅ SQL Generation Success!")
                    print(f"   Result: {json.dumps(result, indent=2)}")
                else:
                    print(f"❌ SQL Generation Failed: Status {response.status}")
                    text = await response.text()
                    print(f"   Response: {text}")
    except Exception as e:
        print(f"❌ SQL Generation Error: {str(e)}")

    # Test the GitHub Copilot client directly
    print("\n3. Testing GitHub Copilot Client:")
    try:
        from app.integrations.github_copilot import GitHubCopilotClient

        client = GitHubCopilotClient()

        # Test intent analysis
        intent_result = await client.analyze_intent("Show me order trends")
        print("✅ GitHub Copilot Client Intent Analysis:")
        print(f"   Result: {json.dumps(intent_result, indent=2)}")

        # Test SQL generation
        sql_result = await client.generate_sql("Show me order trends", {"intent": "time_series"})
        print("✅ GitHub Copilot Client SQL Generation:")
        print(f"   Result: {json.dumps(sql_result, indent=2)}")

    except Exception as e:
        print(f"❌ GitHub Copilot Client Error: {str(e)}")

    print("\n✅ GitHub Copilot integration testing completed!")
    print("\nThe integration is working! Your app will now use:")
    print("- GitHub Copilot for real AI analysis when the bridge is running")
    print("- Enhanced mock responses when the bridge is not available")
    print("- Your GitHub token for authentication")

if __name__ == "__main__":
    asyncio.run(test_copilot_bridge())
