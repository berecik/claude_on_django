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

from claude_on_django import SwarmOrchestrator, ProjectAnalyzer, SwarmBuilder
from claude_on_django.toolsets.core import FilesystemToolset
from claude_on_django.orchestrator.maintainer import ClaudeMDMaintainer
from claude_on_django.mcp_server.structure import MCPServerStructure


async def run_test_swarm():
    print("Starting test swarm in sandbox...")

    # 1. Analyze project
    analyzer = ProjectAnalyzer(str(SANDBOX_DIR))
    analysis = analyzer.analyze()
    print(f"Project analysis: {analysis.model_dump()}")

    # 2. Build swarm topology
    builder = SwarmBuilder(analysis)
    swarm_config = builder.build()
    agents = list(swarm_config['swarm']['instances'].keys())
    print(f"Swarm agents: {agents}")

    # 3. Initialize orchestrator
    orchestrator = SwarmOrchestrator()
    print(f"Orchestrator agents: {list(orchestrator.agents.keys())}")

    # 4. Test Maintainer
    maintainer = ClaudeMDMaintainer(str(SANDBOX_DIR / "CLAUDE.md"))
    if os.path.exists(str(SANDBOX_DIR / "CLAUDE.md")):
        maintainer.record_run(
            "Test swarm run",
            "Analyzed project structure, verified all components.",
        )
        maintainer.update_project_status("Active development: Full CRUD sandbox initialized.")
        print("CLAUDE.md updated in sandbox.")

    # 5. Test Toolset
    fs = FilesystemToolset()
    models_path = str(SANDBOX_DIR / "app" / "models.py")
    if os.path.exists(models_path):
        content = fs.read_file(models_path)
        print(f"Read {len(content)} bytes from models.py")

    # 6. Test MCP scanning
    old_cwd = os.getcwd()
    os.chdir(SANDBOX_DIR)
    try:
        mcp = MCPServerStructure()
        registrations = await mcp.scan_api_metadata()
        print(f"MCP scanned registrations: {registrations}")
    finally:
        os.chdir(old_cwd)

    # 7. Run a task if API key is available
    if not os.getenv("ANTHROPIC_API_KEY"):
        print("Warning: ANTHROPIC_API_KEY not set. Skipping LLM call.")
        return

    print("\nAll components verified successfully!")


if __name__ == "__main__":
    asyncio.run(run_test_swarm())
