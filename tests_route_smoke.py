# Quick smoke test for route_to_agent
import asyncio
from zombie_openai_router import route_to_agent
from zombie_openai_router import ChatMessage

queries = [
    ("Write documentation for login system", "documentation"),
    ("তুমি কে?", "bengali_nlp"),
    ("Review this function", "code_review"),
    ("Generate a Python function", "code_generation"),
    ("Test API endpoint health", "testing"),
    ("Deploy Laravel app on server", "deployment"),
]

async def run_tests():
    for q, expected in queries:
        messages = [ChatMessage(role='user', content=q)]
        agent_key, agent_url = await route_to_agent('gpt-4', messages)
        print(f"Query: {q}\nExpected: {expected}\nRouted: {agent_key}\nResult: {'✅' if agent_key==expected else '❌'}\n")

if __name__ == '__main__':
    asyncio.run(run_tests())
