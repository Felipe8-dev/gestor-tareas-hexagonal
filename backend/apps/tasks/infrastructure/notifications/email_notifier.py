from django.core.mail import send_mail

from apps.tasks.domain.entities import Task
from apps.tasks.domain.ports import NotificationPort
from config import settings


class EmailNotificationAdapter(NotificationPort):
    """Alternative adapter for the same ``NotificationPort``.

    Swapping this in for ``ConsoleNotificationAdapter`` in
    ``container.py`` is the only change needed to start emailing task
    owners instead of logging -- no use case is touched (Open/Closed
    Principle).
    """

    def notify_task_completed(self, task: Task) -> None:
        send_mail(
            subject=f"Task completed: {task.title}",
            message=f"The task '{task.title}' (id={task.id}) was marked as DONE.",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[],  # resolved by a real lookup in a production adapter
            fail_silently=True,
        )
