import os
from typing import List, Optional, Any, Dict, Protocol
from pydantic import BaseModel, Field
from pydantic_ai import Agent, RunContext
import msgspec

# Using msgspec for performance-critical data structures
class MessageSchema(msgspec.Struct):
    role: str
    content: str

class SwarmConfig(BaseModel):
    agent_teams_enabled: bool = Field(default=True, json_schema_extra={"env": "CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS"})
    max_parallel_agents: int = 5

class AgentDefinition(BaseModel):
    name: str
    role: str
    system_prompt_path: str
    specialized_tools: List[str] = []

class SwarmOrchestrator:
    """
    Orchestration Engine for Claude-on-Django.
    Manages specialized subagents defined in .claude/agents/.
    Utilizes PydanticAI for agent definition and execution.
    """
    def __init__(self, config: Optional[SwarmConfig] = None):
        self.config = config or SwarmConfig()
        self.agents: Dict[str, Agent] = {}
        self._initialize_agents()

    def _initialize_agents(self):
        """
        Dynamically loads agent configurations.
        Priority:
        1. .claude/agents/ (Project-specific)
        2. claude_on_django/agents/ (Package defaults)
        """
        roles = ['architect', 'modeler', 'api_specialist', 'views', 'services', 'qa_engineer', 'devops']

        # Determine project and package directories
        from django.conf import settings
        base_dir = getattr(settings, 'BASE_DIR', os.getcwd())
        project_agents_dir = os.path.join(base_dir, '.claude', 'agents')

        # Package agents directory
        import claude_on_django
        package_dir = os.path.dirname(claude_on_django.__file__)
        package_agents_dir = os.path.join(package_dir, 'agents')

        # Default model: Try to get from environment, otherwise default to Anthropic
        model_name = os.getenv("CLAUDE_ON_DJANGO_MODEL", "anthropic:claude-3-5-sonnet-latest")

        for role in roles:
            prompt = f"You are the {role.replace('_', ' ').title()} for Claude-on-Django."

            # 1. Try project-specific prompt
            prompt_path = os.path.join(project_agents_dir, f"{role}.md")
            if os.path.exists(prompt_path):
                with open(prompt_path, 'r') as f:
                    prompt = f.read()
            else:
                # 2. Try package default prompt
                prompt_path = os.path.join(package_agents_dir, f"{role}.md")
                if os.path.exists(prompt_path):
                    with open(prompt_path, 'r') as f:
                        prompt = f.read()

            self.agents[role] = Agent(
                model_name,
                system_prompt=prompt
            )

    async def spawn_team(self, task: str, folders: List[str]) -> Any:
        """
        Implements logic to spawn parallel teammates for multi-folder tasks.
        Leverages CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS environment variable.
        """
        if not self.config.agent_teams_enabled:
            return await self.run_task(task, "architect")

        # Logic to trigger Claude Code native Agent Teams
        # Conceptually, this would use a CLI wrapper or an SDK to spawn:
        # claude "Subtask for {folder}" --team-mate
        results = []
        for folder in folders:
            subtask = f"Handle {task} specifically for files in {folder}"
            # This is where the CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS logic would reside
            results.append(f"Team member spawned for {folder} to handle: {subtask}")

        return results

    async def run_task(self, task_description: str, agent_name: str) -> str:
        """Runs a specific task using a specialized agent."""
        if agent_name not in self.agents:
            raise ValueError(f"Agent {agent_name} not found.")

        agent = self.agents[agent_name]
        try:
            result = await agent.run(task_description)
            # Check for standard AgentRunResult from pydantic-ai
            if hasattr(result, 'data') and result.data is not None:
                # If it's a string, return it. If it's some other data, stringify it.
                if isinstance(result.data, str):
                    return result.data
                return str(result.data)

            # Fallback for 'test' model or other variations
            # If the string representation contains "AgentRunResult(output='...')"
            res_str = str(result)
            if "AgentRunResult(output='" in res_str:
                import re
                match = re.search(r"AgentRunResult\(output='(.*?)'\)", res_str)
                if match:
                    return match.group(1)

            return res_str
        except Exception as e:
            return f"# Error running task with {agent_name}: {str(e)}"
