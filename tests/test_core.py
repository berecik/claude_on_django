import os
import tempfile
import pytest
from claude_on_django.orchestrator.swarm import SwarmOrchestrator, SwarmConfig
from claude_on_django.toolsets.core import FilesystemToolset, BoltCommandToolset
from claude_on_django.orchestrator.maintainer import ClaudeMDMaintainer
from claude_on_django.project_analyzer import ProjectAnalyzer, ProjectAnalysis
from claude_on_django.swarm_builder import SwarmBuilder
from claude_on_django.configuration import Configuration, get_configuration, configure
from claude_on_django.mcp_server.support import MCPSupport


# --- SwarmOrchestrator Tests ---

def test_swarm_orchestrator_init():
    config = SwarmConfig(max_parallel_agents=3)
    orchestrator = SwarmOrchestrator(config=config)
    assert orchestrator.config.max_parallel_agents == 3
    assert len(orchestrator.agents) == 8
    assert 'architect' in orchestrator.agents
    assert 'modeler' in orchestrator.agents
    assert 'api_specialist' in orchestrator.agents
    assert 'views' in orchestrator.agents
    assert 'services' in orchestrator.agents
    assert 'qa_engineer' in orchestrator.agents
    assert 'devops' in orchestrator.agents
    assert 'tasks' in orchestrator.agents


def test_swarm_orchestrator_roles():
    orchestrator = SwarmOrchestrator()
    assert set(orchestrator.ROLES) == {
        'architect', 'modeler', 'api_specialist', 'views',
        'services', 'qa_engineer', 'devops', 'tasks',
    }


# --- FilesystemToolset Tests ---

def test_filesystem_toolset_init():
    toolset = FilesystemToolset()
    assert hasattr(toolset, 'read_file')
    assert hasattr(toolset, 'write_file')
    assert hasattr(toolset, 'grep')


def test_filesystem_toolset_write_read():
    toolset = FilesystemToolset()
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        path = f.name
    try:
        toolset.write_file(path, "hello world")
        content = toolset.read_file(path)
        assert content == "hello world"
    finally:
        os.unlink(path)


# --- BoltCommandToolset Tests ---

def test_bolt_command_toolset_init():
    toolset = BoltCommandToolset()
    assert hasattr(toolset, 'run_bolt')
    assert hasattr(toolset, 'build')
    assert hasattr(toolset, 'test')
    assert hasattr(toolset, 'migrate')
    assert hasattr(toolset, 'makemigrations')


# --- ClaudeMDMaintainer Tests ---

def test_claude_md_maintainer_init():
    maintainer = ClaudeMDMaintainer(file_path="TEST_CLAUDE.md")
    assert maintainer.file_path == "TEST_CLAUDE.md"


def test_claude_md_maintainer_record_run():
    with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
        f.write("# Test\n")
        path = f.name
    try:
        maintainer = ClaudeMDMaintainer(file_path=path)
        maintainer.record_run("test task", "test decision")
        with open(path) as f:
            content = f.read()
        assert "test task" in content
        assert "test decision" in content
    finally:
        os.unlink(path)


# --- ProjectAnalyzer Tests ---

def test_project_analyzer_empty_project():
    with tempfile.TemporaryDirectory() as tmpdir:
        analyzer = ProjectAnalyzer(tmpdir)
        analysis = analyzer.analyze()
        assert isinstance(analysis, ProjectAnalysis)
        assert analysis.api_only is True  # no templates dir
        assert analysis.database == "sqlite3"
        assert analysis.deployment == "unknown"


def test_project_analyzer_detects_pytest():
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "conftest.py"), 'w') as f:
            f.write("import pytest\n")
        analyzer = ProjectAnalyzer(tmpdir)
        analysis = analyzer.analyze()
        assert analysis.test_framework == "pytest"


def test_project_analyzer_detects_docker():
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "Dockerfile"), 'w') as f:
            f.write("FROM python:3.12\n")
        analyzer = ProjectAnalyzer(tmpdir)
        analysis = analyzer.analyze()
        assert analysis.deployment == "docker"


def test_project_analyzer_detects_heroku():
    with tempfile.TemporaryDirectory() as tmpdir:
        with open(os.path.join(tmpdir, "Procfile"), 'w') as f:
            f.write("web: gunicorn app.wsgi\n")
        analyzer = ProjectAnalyzer(tmpdir)
        analysis = analyzer.analyze()
        assert analysis.deployment == "heroku"


def test_project_analyzer_detects_custom_patterns():
    with tempfile.TemporaryDirectory() as tmpdir:
        app_dir = os.path.join(tmpdir, "myapp")
        os.makedirs(os.path.join(app_dir, "services"))
        os.makedirs(os.path.join(app_dir, "serializers"))
        analyzer = ProjectAnalyzer(tmpdir)
        analysis = analyzer.analyze()
        assert analysis.custom_patterns.get("has_services") is True
        assert analysis.custom_patterns.get("has_serializers") is True


# --- SwarmBuilder Tests ---

def test_swarm_builder_api_only():
    analysis = ProjectAnalysis(api_only=True, test_framework="pytest")
    builder = SwarmBuilder(analysis)
    config = builder.build()
    assert config['version'] == 1
    assert config['swarm']['main'] == 'architect'
    instances = config['swarm']['instances']
    assert 'architect' in instances
    assert 'modeler' in instances
    assert 'api_specialist' in instances
    assert 'views' not in instances  # API-only, no views
    assert 'qa_engineer' in instances
    assert 'devops' in instances


def test_swarm_builder_fullstack():
    analysis = ProjectAnalysis(api_only=False, test_framework="pytest")
    builder = SwarmBuilder(analysis)
    config = builder.build()
    instances = config['swarm']['instances']
    assert 'views' in instances
    assert 'architect' in instances


def test_swarm_builder_with_celery():
    analysis = ProjectAnalysis(has_celery=True)
    builder = SwarmBuilder(analysis)
    config = builder.build()
    instances = config['swarm']['instances']
    assert 'tasks' in instances


def test_swarm_builder_without_celery():
    analysis = ProjectAnalysis(has_celery=False)
    builder = SwarmBuilder(analysis)
    config = builder.build()
    instances = config['swarm']['instances']
    assert 'tasks' not in instances


def test_swarm_builder_architect_connections():
    analysis = ProjectAnalysis(api_only=False, has_graphql=True, has_celery=True)
    builder = SwarmBuilder(analysis)
    config = builder.build()
    architect = config['swarm']['instances']['architect']
    assert 'modeler' in architect['connections']
    assert 'api_specialist' in architect['connections']
    assert 'views' in architect['connections']
    assert 'graphql' in architect['connections']
    assert 'tasks' in architect['connections']
    assert 'qa_engineer' in architect['connections']
    assert 'devops' in architect['connections']


# --- Configuration Tests ---

def test_configuration_defaults():
    config = Configuration()
    assert "claude-sonnet-4-6" in config.default_model
    assert config.vibe_mode is True
    assert config.max_parallel_agents == 5


def test_configure_override():
    config = configure(default_model="anthropic:claude-opus-4-6", vibe_mode=False)
    assert config.default_model == "anthropic:claude-opus-4-6"
    assert config.vibe_mode is False
    # Reset
    configure()


# --- MCPSupport Tests ---

def test_mcp_support_resources():
    resources = MCPSupport.available_resources()
    assert "django" in resources
    assert "drf" in resources


def test_mcp_support_installation_instructions():
    instructions = MCPSupport.installation_instructions()
    assert isinstance(instructions, list)
