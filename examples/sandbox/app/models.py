from django.db import models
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
