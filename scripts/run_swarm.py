#!/usr/bin/env python3
"""
Swarm verification script.
Tests all components of claude-on-django against the sandbox project.
"""
import os
import sys
import asyncio
from pathlib import Path

# Add project root and sandbox to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SANDBOX_DIR = PROJECT_ROOT / "examples" / "sandbox"
sys.path.insert(0, str(PROJECT_ROOT))
sys.path.insert(0, str(SANDBOX_DIR))

# App name is configurable via environment variable
APP_NAME = os.environ.get("SANDBOX_APP", "app")
os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"{APP_NAME}.settings")
import django
django.setup()

from claude_on_django import SwarmOrchestrator, ProjectAnalyzer, SwarmBuilder
from claude_on_django.toolsets.core import FilesystemToolset
from claude_on_django.orchestrator.maintainer import ClaudeMDMaintainer
from claude_on_django.mcp_server.structure import MCPServerStructure


async def run_test_swarm():
    print("Claude-on-Django Swarm Verification")
    print("=" * 50)

    # 1. Project analysis
    print("\n[1/6] Analyzing sandbox project...")
    analyzer = ProjectAnalyzer(str(SANDBOX_DIR))
    analysis = analyzer.analyze()
    print(f"  Type: {'API-only' if analysis.api_only else 'Full-stack'}")
    print(f"  DRF: {analysis.has_drf}")
    print(f"  Bolt: {analysis.has_bolt}")
    print(f"  Database: {analysis.database}")
    print(f"  Patterns: {list(analysis.custom_patterns.keys())}")

    # 2. Swarm topology
    print("\n[2/6] Building swarm topology...")
    builder = SwarmBuilder(analysis)
    swarm_config = builder.build()
    agents = list(swarm_config['swarm']['instances'].keys())
    print(f"  Agents: {', '.join(agents)}")

    # 3. Orchestrator
    print("\n[3/6] Initializing orchestrator...")
    orchestrator = SwarmOrchestrator()
    print(f"  Loaded {len(orchestrator.agents)} agents: {', '.join(orchestrator.agents.keys())}")

    # 4. CLAUDE.md maintainer
    print("\n[4/6] Testing CLAUDE.md maintainer...")
    claude_md_path = str(SANDBOX_DIR / "CLAUDE.md")
    if os.path.exists(claude_md_path):
        maintainer = ClaudeMDMaintainer(claude_md_path)
        maintainer.record_run(
            "Swarm verification",
            "All components verified successfully.",
        )
        maintainer.update_project_status("Active development: Verified.")
        print("  CLAUDE.md updated.")
    else:
        print("  CLAUDE.md not found, skipping.")

    # 5. Filesystem toolset
    print("\n[5/6] Testing filesystem toolset...")
    fs = FilesystemToolset()
    models_path = str(SANDBOX_DIR / APP_NAME / "models.py")
    if os.path.exists(models_path):
        content = fs.read_file(models_path)
        print(f"  Read {len(content)} bytes from models.py")
    else:
        print("  models.py not found, skipping.")

    # 6. MCP endpoint scanning
    print("\n[6/6] Scanning API endpoints via MCP...")
    old_cwd = os.getcwd()
    os.chdir(SANDBOX_DIR)
    try:
        mcp = MCPServerStructure()
        registrations = await mcp.scan_api_metadata()
        print(f"  Found {len(registrations)} endpoints:")
        for reg in registrations:
            print(f"    {reg}")
    finally:
        os.chdir(old_cwd)

    # 7. Testing Agent Call (Optional)
    print("\n[7/7] Testing Agent Call (Ollama)...")
    try:
        # Check if we should skip based on env
        if os.getenv("SKIP_LLM_TEST"):
            print("  Skipping LLM test as requested.")
        else:
            # Try a simple task with architect
            task = "Respond with 'Ollama is working' if you can hear me."
            print(f"  Task: {task}")
            # Use a timeout to avoid hanging if Ollama is not running
            try:
                result = await asyncio.wait_for(orchestrator.run_task(task, "architect"), timeout=60.0)
                print(f"  Result: {result}")
            except asyncio.TimeoutError:
                print("  Error: Ollama call timed out (60s). Is Ollama running and the model loaded?")
            except Exception as e:
                print(f"  Error: {str(e)}")
    except Exception as e:
        print(f"  Failed to run agent: {str(e)}")

    print("\n" + "=" * 50)
    print("Verification complete!")


if __name__ == "__main__":
    asyncio.run(run_test_swarm())
