import os
from pydantic import BaseModel, Field


class Configuration(BaseModel):
    """
    Global configuration for Claude-on-Django.
    Ported from claude-on-rails Configuration.
    """
    default_model: str = Field(
        default_factory=lambda: os.getenv("CLAUDE_ON_DJANGO_MODEL", "ollama:qwen2.5-coder:32b")
    )
    ollama_model: str = Field(
        default_factory=lambda: os.getenv("OLLAMA_MODEL", "qwen2.5-coder:32b")
    )
    claude_model: str = Field(
        default_factory=lambda: os.getenv("CLAUDE_MODEL", "anthropic:claude-3-5-sonnet-latest")
    )
    provider: str = Field(
        default_factory=lambda: os.getenv("CLAUDE_ON_DJANGO_PROVIDER", "ollama")
    )
    ollama_base_url: str = Field(
        default_factory=lambda: os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
    )
    vibe_mode: bool = True
    session_directory: str = ".claude-on-django/sessions"
    log_directory: str = ".claude-on-django/logs"
    agent_teams_enabled: bool = Field(
        default_factory=lambda: bool(os.getenv("CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"))
    )
    max_parallel_agents: int = 5


# Singleton configuration
_configuration = None


def get_configuration() -> Configuration:
    global _configuration
    if _configuration is None:
        _configuration = Configuration()
    return _configuration


def configure(**kwargs) -> Configuration:
    global _configuration
    _configuration = Configuration(**kwargs)
    return _configuration
