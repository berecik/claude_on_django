from django.db import models
import msgspec

class Project(models.Model):
    name = models.CharField(max_length=255)
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'busybox_project'

class ProjectSchema(msgspec.Struct):
    name: str
    description: str
