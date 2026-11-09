"""DRF serializers: input validation and output representation for the
HTTP adapter. They never touch the ORM directly -- they only shape
data going into/out of the use cases."""
from rest_framework import serializers

from apps.tasks.domain.entities import TaskStatus


class ProjectOutputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    description = serializers.CharField(allow_blank=True)
    owner_id = serializers.IntegerField()
    created_at = serializers.DateTimeField()


class CreateProjectSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=200)
    description = serializers.CharField(allow_blank=True, required=False, default="")


class TaskOutputSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    title = serializers.CharField()
    description = serializers.CharField(allow_blank=True)
    status = serializers.CharField()
    project_id = serializers.IntegerField()
    assignee_id = serializers.IntegerField(allow_null=True)
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()


class CreateTaskSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=200)
    description = serializers.CharField(allow_blank=True, required=False, default="")
    assignee_id = serializers.IntegerField(required=False, allow_null=True, default=None)


class ChangeTaskStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[s.value for s in TaskStatus])


class AssignTaskSerializer(serializers.Serializer):
    assignee_id = serializers.IntegerField(allow_null=True)
