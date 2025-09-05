#!/usr/bin/env python3
"""
Test GitHub Copilot API access
"""
import asyncio
import aiohttp
import json

async def test_github_copilot():
    """Test if we can access GitHub Copilot API"""
    token = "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"

    headers = {
        "Authorization": f"token {token}",
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "AI-Analytics-Dashboard"
    }

    # Test basic GitHub API access first
    async with aiohttp.ClientSession() as session:
        print("Testing GitHub API access...")

        try:
            async with session.get("https://api.github.com/user", headers=headers) as response:
                if response.status == 200:
                    user_data = await response.json()
                    print(f"✅ GitHub API access successful! User: {user_data.get('login')}")
                else:
                    print(f"❌ GitHub API access failed: {response.status}")
                    return False
        except Exception as e:
            print(f"❌ Error accessing GitHub API: {e}")
            return False

        # Now test if we can access Copilot-related endpoints
        print("\nTesting Copilot access...")

        # Try to access user's copilot settings or usage
        copilot_endpoints = [
            "https://api.github.com/user/copilot/billing",
            "https://api.github.com/copilot/usage",
            "https://api.github.com/user/copilot"
        ]

        for endpoint in copilot_endpoints:
            try:
                async with session.get(endpoint, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        print(f"✅ {endpoint}: Success")
                        print(f"   Data: {json.dumps(data, indent=2)[:200]}...")
                    else:
                        print(f"⚠️  {endpoint}: Status {response.status}")
            except Exception as e:
                print(f"❌ {endpoint}: Error {e}")

        # Test a chat completion-style request (this might not work as GitHub doesn't expose this directly)
        print("\nTesting chat completion request...")
        chat_data = {
            "messages": [
                {"role": "user", "content": "What is the intent of this query: 'show me top merchants'?"}
            ],
            "model": "gpt-4"
        }

        chat_headers = {
            **headers,
            "Content-Type": "application/json"
        }

        # Try different possible endpoints
        chat_endpoints = [
            "https://api.github.com/copilot/chat/completions",
            "https://api.github.com/v1/chat/completions",
            "https://copilot-proxy.githubusercontent.com/v1/chat/completions"
        ]

        for endpoint in chat_endpoints:
            try:
                async with session.post(endpoint, headers=chat_headers, json=chat_data) as response:
                    if response.status == 200:
                        data = await response.json()
                        print(f"✅ Chat completion at {endpoint}: Success!")
                        print(f"   Response: {json.dumps(data, indent=2)[:300]}...")
                        return True
                    else:
                        print(f"⚠️  Chat completion at {endpoint}: Status {response.status}")
                        if response.status == 404:
                            print("   (Endpoint not found - expected)")
                        else:
                            text = await response.text()
                            print(f"   Response: {text[:200]}...")
            except Exception as e:
                print(f"❌ Chat completion at {endpoint}: Error {e}")

    return False

if __name__ == "__main__":
    result = asyncio.run(test_github_copilot())
    if not result:
        print("\n💡 Direct GitHub Copilot API access might not be available.")
        print("   We'll need to use a different approach or fall back to OpenAI API.")
