from django.db import models
from django.contrib.auth.models import User
import msgspec

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)

class Project(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)

class Task(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    assignee = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    is_completed = models.BooleanField(default=False)

class UserSchema(msgspec.Struct):
    id: int
    username: str

class ProjectSchema(msgspec.Struct):
    id: int
    name: str
    description: str

class TaskSchema(msgspec.Struct):
    id: int
    title: str
    is_completed: bool
