
from rest_framework import serializers
from .models import LeaveBalance
from core.serializers import UserSerializer
from leaves.serializers import LeaveTypeSerializer
from core.models import User # Import User model
from leaves.models import LeaveType # Import LeaveType model

class LeaveBalanceSerializer(serializers.ModelSerializer):
    employee = UserSerializer(read_only=True)
    employee_id = serializers.PrimaryKeyRelatedField(queryset=User.objects.all(), source='employee', write_only=True)
    leave_type = LeaveTypeSerializer(read_only=True)
    leave_type_id = serializers.PrimaryKeyRelatedField(queryset=LeaveType.objects.all(), source='leave_type', write_only=True)
    remaining_days = serializers.DecimalField(max_digits=5, decimal_places=2, read_only=True)

    class Meta:
        model = LeaveBalance
        fields = ["id", "employee", "employee_id", "leave_type", "leave_type_id", "year", "allocated_days", "used_days", "remaining_days", "last_updated"]
        read_only_fields = ["used_days", "last_updated"]


