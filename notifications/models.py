
from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import User

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ("Request_Submitted", _("Request Submitted")),
        ("Request_Approved", _("Request Approved")),
        ("Request_Rejected", _("Request Rejected")),
        ("Balance_Low", _("Balance Low")),
        ("Reminder", _("Reminder")),
        ("Manual_Adjustment", _("Manual Balance Adjustment")),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name="notifications", verbose_name=_("Recipient"))
    message = models.TextField(verbose_name=_("Message"))
    link = models.URLField(max_length=200, blank=True, null=True, verbose_name=_("Link"))
    is_read = models.BooleanField(default=False, verbose_name=_("Is Read"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created At"))
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES, verbose_name=_("Notification Type"))

    class Meta:
        verbose_name = _("Notification")
        verbose_name_plural = _("Notifications")
        ordering = ["-created_at"]

    def __str__(self):
        return f"Notification for {self.recipient.username} - {self.notification_type}"


