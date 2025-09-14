
from rest_framework import serializers
from .models import LeaveType, LeaveRequest
from core.serializers import UserSerializer
from core.models import User # Import User model

class LeaveTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = LeaveType
        fields = ["id", "name", "is_paid", "is_accumulative", "max_days_per_year", "requires_document", "is_active"]

class LeaveRequestSerializer(serializers.ModelSerializer):
    employee = UserSerializer(read_only=True)
    leave_type = LeaveTypeSerializer(read_only=True)
    leave_type_id = serializers.PrimaryKeyRelatedField(queryset=LeaveType.objects.all(), source="leave_type", write_only=True)
    approved_by = UserSerializer(read_only=True)
    approved_by_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source="approved_by", write_only=True, required=False)

    class Meta:
        model = LeaveRequest
        fields = [
            "id",
            "employee",
            "leave_type",
            "leave_type_id",
            "start_date",
            "end_date",
            "num_days",
            "status",
            "reason",
            "manager_comment",
            "document",
            "submitted_at",
            "approved_by",
            "approved_by_id",
            "approved_at",
        ]
        read_only_fields = ["employee", "status", "num_days", "submitted_at", "approved_by", "approved_at"]

    def validate(self, data):
        # Add validation logic here (e.g., check for overlapping leaves, sufficient balance)
        return data


