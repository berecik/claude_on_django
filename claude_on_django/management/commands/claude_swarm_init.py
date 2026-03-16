import os
from django.core.management.base import BaseCommand
from django.conf import settings

class Command(BaseCommand):
    help = 'Analyzes the project directory and generates the .claude/ configuration folder.'

    def handle(self, *args, **options):
        claude_dir = os.path.join(settings.BASE_DIR, '.claude')
        agents_dir = os.path.join(claude_dir, 'agents')

        os.makedirs(agents_dir, exist_ok=True)

        # Agent role mapping: Role name to specialized prompt features
        agents = {
            'Architect': 'High-level system design and project structure.',
            'Modeler': 'Django models and database schema design using async ORM.',
            'API_Specialist': 'High-performance endpoints with msgspec and Actix-Web integration.',
            'Views': 'Django templates and UI components for full-stack apps.',
            'Services': 'Business logic and service layer implementation.',
            'QA_Engineer': 'System integrity through TDD, writing and running tests with pytest.',
            'DevOps': 'Deployment, infrastructure, and CI/CD pipelines for Django-Bolt.'
        }

        for agent, description in agents.items():
            agent_file = os.path.join(agents_dir, f'{agent.lower()}.md')
            if not os.path.exists(agent_file):
                with open(agent_file, 'w') as f:
                    f.write(f'# {agent.replace("_", " ")} System Prompt\n\n')
                    f.write(f'You are the {agent.replace("_", " ")} for Claude-on-Django.\n')
                    f.write(f'Responsibility: {description}\n\n')
                    f.write('## Performance Paradigm\n')
                    f.write('- **Asynchronous Operations**: You MUST use asynchronous Django ORM methods (e.g., `aget()`, `afilter()`).\n')
                    f.write('- **Type Safety**: Use `msgspec.Struct` for all API schemas.\n')
                    f.write('- **Authentication**: Default to JWT for stateless APIs and OAuth2 for external registrations (Apple, Google).\n')
                self.stdout.write(self.style.SUCCESS(f'Created {agent_file}'))
            else:
                self.stdout.write(self.style.WARNING(f'{agent_file} already exists.'))

        # Initialize CLAUDE.md
        claude_md = os.path.join(settings.BASE_DIR, 'CLAUDE.md')
        if not os.path.exists(claude_md):
            with open(claude_md, 'w') as f:
                f.write('# Claude-on-Django Project Status\n\n')
                f.write('## Current Architecture\n')
                f.write('- SwarmOrchestrator based on PydanticAI\n')
                f.write('- Django-Bolt ecosystem\n')
            self.stdout.write(self.style.SUCCESS(f'Created {claude_md}'))

        self.stdout.write(self.style.SUCCESS('Claude Swarm initialization complete.'))
