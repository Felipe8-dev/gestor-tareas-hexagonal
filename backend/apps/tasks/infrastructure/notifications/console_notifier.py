import logging

from apps.tasks.domain.entities import Task
from apps.tasks.domain.ports import NotificationPort

logger = logging.getLogger(__name__)


class ConsoleNotificationAdapter(NotificationPort):
    """Default adapter: logs completion events. Cheap for local/dev use
    and for tests that don't care about the delivery channel."""

    def notify_task_completed(self, task: Task) -> None:
        logger.info("Task #%s '%s' was marked as DONE", task.id, task.title)
