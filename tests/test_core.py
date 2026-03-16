import pytest
from claude_on_django.orchestrator.swarm import SwarmOrchestrator, SwarmConfig
from claude_on_django.toolsets.core import FilesystemToolset, BoltCommandToolset
from claude_on_django.orchestrator.maintainer import ClaudeMDMaintainer

def test_swarm_orchestrator_init():
    config = SwarmConfig(max_parallel_agents=3)
    orchestrator = SwarmOrchestrator(config=config)
    assert orchestrator.config.max_parallel_agents == 3
    assert len(orchestrator.agents) == 7
    assert 'api_specialist' in orchestrator.agents
    assert 'views' in orchestrator.agents
    assert 'devops' in orchestrator.agents

def test_filesystem_toolset_init():
    toolset = FilesystemToolset()
    assert hasattr(toolset, 'read_file')
    assert hasattr(toolset, 'write_file')
    assert hasattr(toolset, 'grep')

def test_bolt_command_toolset_init():
    toolset = BoltCommandToolset()
    assert hasattr(toolset, 'run_bolt')
    assert hasattr(toolset, 'build')
    assert hasattr(toolset, 'test')

def test_claude_md_maintainer_init():
    maintainer = ClaudeMDMaintainer(file_path="TEST_CLAUDE.md")
    assert maintainer.file_path == "TEST_CLAUDE.md"
