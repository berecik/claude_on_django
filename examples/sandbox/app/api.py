import msgspec
from django.contrib.auth.models import User
from .models import Project, Task, ProjectSchema, TaskSchema

class MockRouter:
    def get(self, path):
        def decorator(func): return func
        return decorator
    def post(self, path):
        def decorator(func): return func
        return decorator
    def put(self, path):
        def decorator(func): return func
        return decorator
    def delete(self, path):
        def decorator(func): return func
        return decorator
    def patch(self, path):
        def decorator(func): return func
        return decorator

router = MockRouter()

@router.post("/auth/login")
async def login(username, password):
    return {"token": "mock-jwt-token"}

@router.post("/auth/register-oauth")
async def register_oauth(provider, token):
    return {"status": "success"}

@router.get("/projects")
async def list_projects():
    projects = []
    async for p in Project.objects.all():
        projects.append(ProjectSchema(id=p.id, name=p.name, description=p.description))
    return projects

@router.post("/projects")
async def create_project(data: ProjectSchema):
    p = await Project.objects.acreate(name=data.name, description=data.description, owner_id=1)
    return ProjectSchema(id=p.id, name=p.name, description=p.description)

@router.get("/projects/{id}")
async def get_project(id: int):
    p = await Project.objects.aget(id=id)
    return ProjectSchema(id=p.id, name=p.name, description=p.description)

@router.put("/projects/{id}")
async def update_project(id: int, data: ProjectSchema):
    p = await Project.objects.aget(id=id)
    p.name = data.name
    p.description = data.description
    await p.asave()
    return ProjectSchema(id=p.id, name=p.name, description=p.description)

@router.delete("/projects/{id}")
async def delete_project(id: int):
    p = await Project.objects.aget(id=id)
    await p.adelete()
    return {"status": "deleted"}

@router.get("/projects/{project_id}/tasks")
async def list_tasks(project_id: int):
    tasks = []
    async for t in Task.objects.filter(project_id=project_id):
        tasks.append(TaskSchema(id=t.id, title=t.title, is_completed=t.is_completed))
    return tasks

@router.post("/projects/{project_id}/tasks")
async def create_task(project_id: int, data: TaskSchema):
    t = await Task.objects.acreate(project_id=project_id, title=data.title, is_completed=data.is_completed)
    return TaskSchema(id=t.id, title=t.title, is_completed=t.is_completed)
