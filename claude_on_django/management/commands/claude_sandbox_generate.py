import os
import sys
from django.core.management.base import BaseCommand
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Generates a complete sandbox project from scratch.'

    def add_arguments(self, parser):
        parser.add_argument('--path', type=str, help='Path where to generate the sandbox', default='examples/sandbox')

    def handle(self, *args, **options):
        path = options['path']
        self.stdout.write(f"Generating sandbox at {path}...")

        # Create directory structure
        os.makedirs(os.path.join(path, 'app'), exist_ok=True)
        os.makedirs(os.path.join(path, 'app', 'migrations'), exist_ok=True)

        # 1. Generate manage.py
        manage_py_content = """import os
import sys
from pathlib import Path

# Add project root to sys.path to find claude_on_django
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from django.core.management import execute_from_command_line

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "app.settings")
    execute_from_command_line(sys.argv)
"""
        with open(os.path.join(path, 'manage.py'), 'w') as f:
            f.write(manage_py_content)
        self.stdout.write(self.style.SUCCESS("Created manage.py"))

        # 2. Generate app/__init__.py
        with open(os.path.join(path, 'app', '__init__.py'), 'w') as f:
            pass

        # 3. Generate app/migrations/__init__.py
        with open(os.path.join(path, 'app', 'migrations', '__init__.py'), 'w') as f:
            pass

        # 4. Generate app/settings.py
        settings_content = """import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = 'sandbox-secret-key'
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'claude_on_django',
    'app',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
"""
        with open(os.path.join(path, 'app', 'settings.py'), 'w') as f:
            f.write(settings_content)
        self.stdout.write(self.style.SUCCESS("Created app/settings.py"))

        # 5. Generate app/models.py
        models_content = """from django.db import models
from django.contrib.auth.models import User
import msgspec
from typing import Optional

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar_url = models.URLField(blank=True, null=True)
    provider = models.CharField(max_length=50, default='local') # e.g., 'apple', 'google', 'facebook'
    provider_id = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'busybox_user_profile'

class Project(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='projects')
    name = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'busybox_project'

class Task(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    assignee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    title = models.CharField(max_length=255)
    content = models.TextField()
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'busybox_task'

class UserSchema(msgspec.Struct):
    username: str
    email: str
    avatar_url: Optional[str] = None

class ProjectSchema(msgspec.Struct):
    name: str
    description: str
    owner_id: int

class TaskSchema(msgspec.Struct):
    title: str
    content: str
    is_completed: bool
    assignee_id: Optional[int] = None
"""
        with open(os.path.join(path, 'app', 'models.py'), 'w') as f:
            f.write(models_content)
        self.stdout.write(self.style.SUCCESS("Created app/models.py"))

        # 6. Generate app/api.py
        api_content = """from typing import List, Optional, Any
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .models import Project, Task, UserProfile, ProjectSchema, TaskSchema, UserSchema
import msgspec

# Auth Schemas
class JWTSchema(msgspec.Struct):
    access: str
    refresh: str

class LoginSchema(msgspec.Struct):
    username: str
    password: str

class OAuthRegistrationSchema(msgspec.Struct):
    token: str
    provider: str # apple, google, facebook
    email: str

# Mock router for testing scanning
class MockRouter:
    def get(self, path):
        def decorator(func):
            return func
        return decorator
    def post(self, path):
        def decorator(func):
            return func
        return decorator
    def put(self, path):
        def decorator(func):
            return func
        return decorator
    def patch(self, path):
        def decorator(func):
            return func
        return decorator
    def delete(self, path):
        def decorator(func):
            return func
        return decorator

router = MockRouter()

# Auth Endpoints
@router.post("/api/v1/auth/login/")
async def login(data: LoginSchema) -> JWTSchema:
    # Minimal mock implementation
    return JWTSchema(access="mock-access-token", refresh="mock-refresh-token")

@router.post("/api/v1/auth/register/oauth/")
async def register_oauth(data: OAuthRegistrationSchema) -> JWTSchema:
    \"\"\"Supports AppleID, Google ID, Facebook and others.\"\"\"
    # Minimal mock implementation
    return JWTSchema(access="mock-oauth-access-token", refresh="mock-oauth-refresh-token")

# Project CRUD
@router.get("/api/v1/projects/")
async def list_projects() -> List[ProjectSchema]:
    \"\"\"List all projects for the authenticated user.\"\"\"
    projects = []
    # In a real app we'd filter by user
    async for p in Project.objects.all():
        projects.append(ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id))
    return projects

@router.post("/api/v1/projects/")
async def create_project(project: ProjectSchema) -> ProjectSchema:
    \"\"\"Create a new project.\"\"\"
    # Mocking creation logic
    p = await Project.objects.acreate(name=project.name, description=project.description, owner_id=project.owner_id)
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.get("/api/v1/projects/{id}/")
async def get_project(id: int) -> ProjectSchema:
    \"\"\"Retrieve project details.\"\"\"
    p = await Project.objects.aget(id=id)
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.put("/api/v1/projects/{id}/")
async def update_project(id: int, project: ProjectSchema) -> ProjectSchema:
    \"\"\"Update an existing project (Full update).\"\"\"
    p = await Project.objects.aget(id=id)
    p.name = project.name
    p.description = project.description
    await p.asave()
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.patch("/api/v1/projects/{id}/")
async def patch_project(id: int, project: dict) -> ProjectSchema:
    \"\"\"Partial update of a project.\"\"\"
    p = await Project.objects.aget(id=id)
    if 'name' in project:
        p.name = project['name']
    if 'description' in project:
        p.description = project['description']
    await p.asave()
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.delete("/api/v1/projects/{id}/")
async def delete_project(id: int):
    \"\"\"Delete a project.\"\"\"
    p = await Project.objects.aget(id=id)
    await p.adelete()
    return {"status": "deleted"}

# Task Management
@router.get("/api/v1/projects/{id}/tasks/")
async def list_tasks(id: int) -> List[TaskSchema]:
    tasks = []
    async for t in Task.objects.filter(project_id=id):
        tasks.append(TaskSchema(title=t.title, content=t.content, is_completed=t.is_completed, assignee_id=t.assignee_id))
    return tasks

@router.post("/api/v1/projects/{id}/tasks/")
async def create_task(id: int, task: TaskSchema) -> TaskSchema:
    t = await Task.objects.acreate(
        project_id=id,
        title=task.title,
        content=task.content,
        is_completed=task.is_completed,
        assignee_id=task.assignee_id
    )
    return TaskSchema(title=t.title, content=t.content, is_completed=t.is_completed, assignee_id=t.assignee_id)

@router.put("/api/v1/tasks/{task_id}/")
async def update_task(task_id: int, task: TaskSchema) -> TaskSchema:
    t = await Task.objects.aget(id=task_id)
    t.title = task.title
    t.content = task.content
    t.is_completed = task.is_completed
    t.assignee_id = task.assignee_id
    await t.asave()
    return TaskSchema(title=t.title, content=t.content, is_completed=t.is_completed, assignee_id=t.assignee_id)

@router.delete("/api/v1/tasks/{task_id}/")
async def delete_task(task_id: int):
    t = await Task.objects.aget(id=task_id)
    await t.adelete()
    return {"status": "deleted"}

# Sample API registration for Bolt-like registration
def get_api_metadata():
    \"\"\"
    Mock registration for testing the MCP server metadata scanning.
    \"\"\"
    return {
        "project_name": "BusyBox",
        "endpoints": [
            "POST /api/v1/auth/login/",
            "POST /api/v1/auth/register/oauth/",
            "GET /api/v1/projects/",
            "POST /api/v1/projects/",
            "GET /api/v1/projects/{id}/",
            "PUT /api/v1/projects/{id}/",
            "PATCH /api/v1/projects/{id}/",
            "DELETE /api/v1/projects/{id}/",
            "GET /api/v1/projects/{id}/tasks/",
            "POST /api/v1/projects/{id}/tasks/",
            "PUT /api/v1/tasks/{task_id}/",
            "DELETE /api/v1/tasks/{task_id}/",
        ],
        "schemas": ["ProjectSchema", "TaskSchema", "UserSchema", "JWTSchema", "LoginSchema", "OAuthRegistrationSchema"]
    }
"""
        with open(os.path.join(path, 'app', 'api.py'), 'w') as f:
            f.write(api_content)
        self.stdout.write(self.style.SUCCESS("Created app/api.py"))

        # 7. Generate app/tests.py
        tests_content = """import unittest
from django.test import TransactionTestCase
from django.contrib.auth.models import User
from .models import Project, Task, UserProfile, ProjectSchema, TaskSchema
from .api import login, list_projects, create_project, get_project, LoginSchema, OAuthRegistrationSchema, register_oauth
import asyncio

class SandboxTests(TransactionTestCase):
    def test_user_creation(self):
        user = User.objects.create(username="testuser", email="test@example.com")
        self.assertEqual(user.username, "testuser")
        self.assertEqual(User.objects.count(), 1)

    def test_project_crud(self):
        user = User.objects.create(username="owner", email="owner@example.com")

        # Test Create
        project_data = ProjectSchema(name="Test Project", description="Test Description", owner_id=user.id)
        created = asyncio.run(create_project(project_data))
        self.assertEqual(created.name, "Test Project")
        self.assertEqual(Project.objects.count(), 1)

        # Test List
        projects = asyncio.run(list_projects())
        self.assertEqual(len(projects), 1)
        self.assertEqual(projects[0].name, "Test Project")

        # Test Get
        p = Project.objects.get(name="Test Project")
        fetched = asyncio.run(get_project(p.id))
        self.assertEqual(fetched.name, "Test Project")

    def test_task_management(self):
        user = User.objects.create(username="worker", email="worker@example.com")
        project = Project.objects.create(name="Task Project", description="Desc", owner=user)

        from .api import create_task, list_tasks
        task_data = TaskSchema(title="First Task", content="Do something", is_completed=False, assignee_id=user.id)
        created = asyncio.run(create_task(project.id, task_data))
        self.assertEqual(created.title, "First Task")
        self.assertEqual(Task.objects.count(), 1)

        tasks = asyncio.run(list_tasks(project.id))
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0].title, "First Task")

    def test_auth_mocks(self):
        # Login mock
        login_data = LoginSchema(username="testuser", password="password")
        token = asyncio.run(login(login_data))
        self.assertEqual(token.access, "mock-access-token")

        # OAuth mock
        oauth_data = OAuthRegistrationSchema(token="google-token", provider="google", email="user@gmail.com")
        token = asyncio.run(register_oauth(oauth_data))
        self.assertEqual(token.access, "mock-oauth-access-token")
"""
        with open(os.path.join(path, 'app', 'tests.py'), 'w') as f:
            f.write(tests_content)
        self.stdout.write(self.style.SUCCESS("Created app/tests.py"))

        self.stdout.write(self.style.SUCCESS("Sandbox generation complete."))
