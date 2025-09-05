"""
Test script to demonstrate ReAct agent functionality
"""
import asyncio
import sys
import os

# Add the backend app to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

from app.agents.react_agent import ReActAgent

async def test_react_agent():
    """Test the ReAct agent with sample queries"""
    print("🤖 Initializing ReAct Agent for Order Analytics...")

    # Initialize agent
    agent = ReActAgent()

    # Test queries
    test_queries = [
        "Show me the top 5 merchants by revenue this month",
        "What are the total order counts by supplier?",
        "Compare affiliate orders vs standard orders this quarter",
        "Which products had the highest sales volume last week?"
    ]

    for i, query in enumerate(test_queries, 1):
        print(f"\n{'='*60}")
        print(f"🔍 Test Query {i}: {query}")
        print('='*60)

        try:
            # Process query
            result = await agent.process_query(query)

            # Display results
            print(f"✅ Status: {result.get('status', 'unknown')}")
            print(f"🧠 Intent: {result.get('intent', 'unknown')}")
            print(f"📊 Results Count: {len(result.get('results', []))}")

            if result.get('sql_query'):
                print(f"🗄️  Generated SQL:")
                print(f"   {result['sql_query']}")

            if result.get('reasoning'):
                print(f"🤔 Reasoning Steps:")
                for j, step in enumerate(result['reasoning'], 1):
                    print(f"   {j}. {step}")

            if result.get('results'):
                print(f"📈 Sample Results:")
                for j, row in enumerate(result['results'][:3], 1):  # Show first 3 rows
                    print(f"   {j}. {row}")

            if result.get('visualization'):
                viz = result['visualization']
                print(f"📊 Visualization: {viz.get('type', 'unknown')} chart")

            if result.get('error'):
                print(f"❌ Error: {result['error']}")

        except Exception as e:
            print(f"❌ Exception: {str(e)}")

        # Small delay between queries
        await asyncio.sleep(1)

    print(f"\n{'='*60}")
    print("🎉 ReAct Agent Testing Complete!")
    print('='*60)

if __name__ == "__main__":
    asyncio.run(test_react_agent())
