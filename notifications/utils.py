
from .models import Notification
from core.models import User

def create_notification(recipient: User, message: str, notification_type: str, link: str = None):
    Notification.objects.create(
        recipient=recipient,
        message=message,
        notification_type=notification_type,
        link=link
    )


