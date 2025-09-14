
from rest_framework import serializers
from .models import Notification
from core.serializers import UserSerializer

class NotificationSerializer(serializers.ModelSerializer):
    recipient = UserSerializer(read_only=True)

    class Meta:
        model = Notification
        fields = ["id", "recipient", "message", "link", "is_read", "created_at", "notification_type"]
        read_only_fields = ["recipient", "message", "link", "created_at", "notification_type"]


