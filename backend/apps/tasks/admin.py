from django.contrib import admin

from apps.tasks.infrastructure.persistence.models import ProjectModel, TaskModel

admin.site.register(ProjectModel)
admin.site.register(TaskModel)
