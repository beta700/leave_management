
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from .models import LeaveBalance
from .serializers import LeaveBalanceSerializer
from core.permissions import IsAdminOrHR

class LeaveBalanceViewSet(viewsets.ModelViewSet):
    queryset = LeaveBalance.objects.all()
    serializer_class = LeaveBalanceSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role.name in ["Admin", "HR"]:
            return LeaveBalance.objects.all()
        return LeaveBalance.objects.filter(employee=user)

    def perform_create(self, serializer):
        # Only Admin/HR can create balances initially
        if self.request.user.is_superuser or self.request.user.role.name in ["Admin", "HR"]:
            serializer.save()
        else:
            return Response({"detail": "You do not have permission to perform this action."}, status=status.HTTP_403_FORBIDDEN)

    def perform_update(self, serializer):
        # Only Admin/HR can update balances
        if self.request.user.is_superuser or self.request.user.role.name in ["Admin", "HR"]:
            serializer.save()
        else:
            return Response({"detail": "You do not have permission to perform this action."}, status=status.HTTP_403_FORBIDDEN)

    def perform_destroy(self, instance):
        # Only Admin/HR can delete balances
        if self.request.user.is_superuser or self.request.user.role.name in ["Admin", "HR"]:
            instance.delete()
        else:
            return Response({"detail": "You do not have permission to perform this action."}, status=status.HTTP_403_FORBIDDEN)


