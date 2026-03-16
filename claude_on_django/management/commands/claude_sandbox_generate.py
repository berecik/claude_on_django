import os
import sys
import asyncio
from django.core.management.base import BaseCommand
from claude_on_django.orchestrator.swarm import SwarmOrchestrator

class Command(BaseCommand):
    help = 'Generates a complete sandbox project from scratch using AI agents.'

    def add_arguments(self, parser):
        parser.add_argument('--path', type=str, help='Path where to generate the sandbox', default='examples/sandbox')

    def handle(self, *args, **options):
        path = options['path']
        self.stdout.write(f"Generating sandbox at {path} using agents...")

        # Create directory structure
        os.makedirs(os.path.join(path, 'app'), exist_ok=True)
        os.makedirs(os.path.join(path, 'app', 'migrations'), exist_ok=True)

        # Run the generation process asynchronously
        asyncio.run(self.generate_files(path))

        self.stdout.write(self.style.SUCCESS("Sandbox generation complete."))

    async def generate_files(self, path: str):
        orchestrator = SwarmOrchestrator()

        # 1. Generate manage.py
        self.stdout.write("Generating manage.py...")
        manage_py_prompt = """
        Generate a Django manage.py file for a project where the settings are in 'app.settings'.
        It MUST add the parent directory to sys.path so that 'claude_on_django' can be found.
        Example structure to follow:

        import os, sys from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from django.core.management import execute_from_command_line
        if __name__ == "__main__":
            os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.settings")
            execute_from_command_line(sys.argv)

        No extra text, just the code.
        """
        manage_py_content = await orchestrator.run_task(manage_py_prompt, 'architect')
        self._write_file(os.path.join(path, 'manage.py'), self._clean_code(manage_py_content))
        self.stdout.write(self.style.SUCCESS("Created manage.py"))

        # 2. Generate app/__init__.py and app/migrations/__init__.py
        self._write_file(os.path.join(path, 'app', '__init__.py'), "")
        self._write_file(os.path.join(path, 'app', 'migrations', '__init__.py'), "")

        # 3. Generate app/settings.py
        self.stdout.write("Generating app/settings.py...")
        settings_prompt = """
        Generate a standard Django settings.py file for the sandbox project.
        It MUST include:
        - 'claude_on_django' and 'app' in INSTALLED_APPS.
        - DATABASES with 'default' using 'django.db.backends.sqlite3' and 'db.sqlite3' in BASE_DIR.
        - Standard middleware and templates.
        No extra text, just the code.
        """
        settings_content = await orchestrator.run_task(settings_prompt, 'architect')
        self._write_file(os.path.join(path, 'app', 'settings.py'), self._clean_code(settings_content))
        self.stdout.write(self.style.SUCCESS("Created app/settings.py"))

        # 4. Generate app/models.py
        self.stdout.write("Generating app/models.py...")
        models_prompt = """
        Generate Django models for a Task management system in 'app/models.py'.
        Include:
        - UserProfile: one-to-one with User.
        - Project: owner (ForeignKey to User), name, description.
        - Task: project (ForeignKey to Project), assignee (ForeignKey to User), title, content, is_completed.
        - msgspec.Struct schemas for UserSchema, ProjectSchema, and TaskSchema for API serialization.
        No extra text, just the code.
        """
        models_content = await orchestrator.run_task(models_prompt, 'modeler')
        self._write_file(os.path.join(path, 'app', 'models.py'), self._clean_code(models_content))
        self.stdout.write(self.style.SUCCESS("Created app/models.py"))

        # 5. Generate app/api.py
        self.stdout.write("Generating app/api.py...")
        api_prompt = f"""
        Generate a high-performance CRUD API in 'app/api.py' using the models defined in '.models'.
        Include:
        - MockRouter with decorators (@router.get, etc.).
        - Authentication: login, register_oauth.
        - Project CRUD (list, create, get, update, patch, delete).
        - Task management (list tasks for project, create, update, delete).
        - Use 'msgspec' for request/response schemas.
        - Use async ORM methods (acreate, aget, afilter, etc.).
        No extra text, just the code.

        Context models:
        {models_content}
        """
        api_content = await orchestrator.run_task(api_prompt, 'api_specialist')
        self._write_file(os.path.join(path, 'app', 'api.py'), self._clean_code(api_content))
        self.stdout.write(self.style.SUCCESS("Created app/api.py"))

        # 6. Generate app/tests.py
        self.stdout.write("Generating app/tests.py...")
        tests_prompt = f"""
        Generate comprehensive Django tests for the 'app' application in 'app/tests.py'.
        Use 'django.test.TransactionTestCase'.
        Test User creation, Project CRUD via API functions, Task management, and Auth mocks.
        No extra text, just the code.

        Context models and API:
        {models_content}
        {api_content}
        """
        tests_content = await orchestrator.run_task(tests_prompt, 'qa_engineer')
        self._write_file(os.path.join(path, 'app', 'tests.py'), self._clean_code(tests_content))
        self.stdout.write(self.style.SUCCESS("Created app/tests.py"))

        # 7. Generate README.md
        self.stdout.write("Generating README.md...")
        readme_prompt = "Generate a README.md for this sandbox project describing it as a testbed for 'claude-on-django'."
        readme_content = await orchestrator.run_task(readme_prompt, 'architect')
        self._write_file(os.path.join(path, 'README.md'), readme_content)
        self.stdout.write(self.style.SUCCESS("Created README.md"))

        # 8. Generate Makefile
        self.stdout.write("Generating Makefile...")
        makefile_prompt = "Generate a Makefile for the sandbox. Targets: help, init, run, test, swarm, clean."
        makefile_content = await orchestrator.run_task(makefile_prompt, 'architect')
        self._write_file(os.path.join(path, 'Makefile'), self._clean_code(makefile_content))
        self.stdout.write(self.style.SUCCESS("Created Makefile"))

    def _write_file(self, path: str, content: str):
        with open(path, 'w') as f:
            f.write(content)

    def _clean_code(self, content: str) -> str:
        """Removes markdown code blocks if present."""
        if "```" in content:
            # Try to extract content between ```python and ``` or just ``` and ```
            import re
            match = re.search(r'```(?:python)?\n(.*?)\n```', content, re.DOTALL)
            if match:
                return match.group(1)
            # Fallback: remove all lines starting with ```
            lines = content.split('\n')
            lines = [line for line in lines if not line.strip().startswith('```')]
            return '\n'.join(lines)
        return content
