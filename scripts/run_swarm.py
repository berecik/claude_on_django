import os
import sys
import asyncio
from pathlib import Path

# Add project root and sandbox to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SANDBOX_DIR = PROJECT_ROOT / "examples" / "sandbox"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(SANDBOX_DIR))

# Setup Django for sandbox
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.settings")
import django
django.setup()

from claude_on_django.orchestrator.swarm import SwarmOrchestrator
from claude_on_django.toolsets.core import FilesystemToolset, BoltCommandToolset

async def run_test_swarm():
    print("Starting test swarm in sandbox...")

    # Initialize orchestrator
    orchestrator = SwarmOrchestrator()

    # Define a simple task
    task = "Analyze the models in sandbox/app/models.py and suggest a migration strategy."

    print(f"Task: {task}")

    # In a real scenario, this would call pydantic-ai agents.
    # For testing the wiring:
    print(f"Agents Configured: {list(orchestrator.agents.keys())}")

    # We can't actually call Claude API without keys, so we just verify the setup
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Warning: ANTHROPIC_API_KEY not set. Skipping actual LLM call.")
        return

    # result = await orchestrator.run_swarm(task)
    # print(f"Result: {result}")

if __name__ == "__main__":
    asyncio.run(run_test_swarm())
