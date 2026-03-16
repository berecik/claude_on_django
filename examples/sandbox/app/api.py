from typing import List, Optional, Any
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
    """Supports AppleID, Google ID, Facebook and others."""
    # Minimal mock implementation
    return JWTSchema(access="mock-oauth-access-token", refresh="mock-oauth-refresh-token")

# Project CRUD
@router.get("/api/v1/projects/")
async def list_projects() -> List[ProjectSchema]:
    """List all projects for the authenticated user."""
    projects = []
    # In a real app we'd filter by user
    async for p in Project.objects.all():
        projects.append(ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id))
    return projects

@router.post("/api/v1/projects/")
async def create_project(project: ProjectSchema) -> ProjectSchema:
    """Create a new project."""
    # Mocking creation logic
    p = await Project.objects.acreate(name=project.name, description=project.description, owner_id=project.owner_id)
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.get("/api/v1/projects/{id}/")
async def get_project(id: int) -> ProjectSchema:
    """Retrieve project details."""
    p = await Project.objects.aget(id=id)
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.put("/api/v1/projects/{id}/")
async def update_project(id: int, project: ProjectSchema) -> ProjectSchema:
    """Update an existing project (Full update)."""
    p = await Project.objects.aget(id=id)
    p.name = project.name
    p.description = project.description
    await p.asave()
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.patch("/api/v1/projects/{id}/")
async def patch_project(id: int, project: dict) -> ProjectSchema:
    """Partial update of a project."""
    p = await Project.objects.aget(id=id)
    if 'name' in project:
        p.name = project['name']
    if 'description' in project:
        p.description = project['description']
    await p.asave()
    return ProjectSchema(name=p.name, description=p.description, owner_id=p.owner_id)

@router.delete("/api/v1/projects/{id}/")
async def delete_project(id: int):
    """Delete a project."""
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
    """
    Mock registration for testing the MCP server metadata scanning.
    """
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
