
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import LeaveType, LeaveRequest
from .serializers import LeaveTypeSerializer, LeaveRequestSerializer
from core.permissions import IsAdminOrHR, IsManagerOrAdminOrHR, IsEmployeeOrManagerOrHR
from balances.models import LeaveBalance
from datetime import date
from notifications.utils import create_notification # Import notification utility

class LeaveTypeViewSet(viewsets.ModelViewSet):
    queryset = LeaveType.objects.all()
    serializer_class = LeaveTypeSerializer
    permission_classes = [IsAdminOrHR]

class LeaveRequestViewSet(viewsets.ModelViewSet):
    queryset = LeaveRequest.objects.all()
    serializer_class = LeaveRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or user.role.name == 'Admin' or user.role.name == 'HR':
            return LeaveRequest.objects.all()
        elif user.role.name == 'Manager':
            # Manager sees their own requests and requests from their subordinates
            return LeaveRequest.objects.filter(employee__manager=user) | LeaveRequest.objects.filter(employee=user)
        else: # Employee
            return LeaveRequest.objects.filter(employee=user)

    def perform_create(self, serializer):
        employee = self.request.user
        leave_type = serializer.validated_data['leave_type']
        start_date = serializer.validated_data['start_date']
        end_date = serializer.validated_data['end_date']

        # Calculate number of days (simple calculation, can be enhanced to exclude weekends/holidays)
        num_days = (end_date - start_date).days + 1
        leave_request = serializer.save(employee=employee, num_days=num_days)

        # Notify manager about new request
        if employee.manager:
            message = f"New leave request from {employee.username} for {leave_request.num_days} days of {leave_type.name}."
            create_notification(employee.manager, message, "Request_Submitted", link=f"/api/leave-requests/{leave_request.id}/")

        # TODO: Add logic to check leave balance and prevent overlapping leaves

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAdminOrHR])
    def approve(self, request, pk=None):
        leave_request = self.get_object()
        if leave_request.status == 'Pending':
            leave_request.status = 'Approved'
            leave_request.approved_by = request.user
            leave_request.approved_at = timezone.now()
            leave_request.save()

            # Deduct from leave balance
            current_year = leave_request.start_date.year
            balance, created = LeaveBalance.objects.get_or_create(
                employee=leave_request.employee,
                leave_type=leave_request.leave_type,
                year=current_year,
                defaults={'allocated_days': 0} # HR should set initial allocated_days
            )
            balance.used_days += leave_request.num_days
            balance.save()

            # Notify employee about approval
            message = f"Your leave request for {leave_request.leave_type.name} from {leave_request.start_date} to {leave_request.end_date} has been approved."
            create_notification(leave_request.employee, message, "Request_Approved", link=f"/api/leave-requests/{leave_request.id}/")

            return Response({'status': 'leave request approved'}, status=status.HTTP_200_OK)
        return Response({'status': 'Leave request cannot be approved'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsManagerOrAdminOrHR])
    def reject(self, request, pk=None):
        leave_request = self.get_object()
        if leave_request.status == 'Pending':
            leave_request.status = 'Rejected'
            leave_request.manager_comment = request.data.get('manager_comment', '')
            leave_request.save()
            # Notify employee about rejection
            message = f"Your leave request for {leave_request.leave_type.name} from {leave_request.start_date} to {leave_request.end_date} has been rejected. Reason: {leave_request.manager_comment}"
            create_notification(leave_request.employee, message, "Request_Rejected", link=f"/api/leave-requests/{leave_request.id}/")

            return Response({'status': 'leave request rejected'}, status=status.HTTP_200_OK)
        return Response({'status': 'Leave request cannot be rejected'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['post'], permission_classes=[IsEmployeeOrManagerOrHR])
    def cancel(self, request, pk=None):
        leave_request = self.get_object()
        # Only employee who submitted or HR/Admin can cancel if not already approved/rejected
        if leave_request.employee == request.user and leave_request.status == 'Pending':
            leave_request.status = 'Cancelled'
            leave_request.save()
            # Notify manager/HR about cancellation
            if leave_request.employee.manager:
                message = f"Leave request for {leave_request.employee.username} for {leave_request.leave_type.name} has been cancelled by employee."
                create_notification(leave_request.employee.manager, message, "Cancelled", link=f"/api/leave-requests/{leave_request.id}/")
            # TODO: Notify HR if needed
            return Response({'status': 'leave request cancelled'}, status=status.HTTP_200_OK)
        elif (request.user.is_superuser or request.user.role.name in ['Admin', 'HR']) and leave_request.status in ['Pending', 'Approved']:
            # If approved, revert balance deduction
            if leave_request.status == 'Approved':
                current_year = leave_request.start_date.year
                balance = LeaveBalance.objects.get(
                    employee=leave_request.employee,
                    leave_type=leave_request.leave_type,
                    year=current_year
                )
                balance.used_days -= leave_request.num_days
                balance.save()
            leave_request.status = 'Cancelled'
            leave_request.save()
            # Notify employee about cancellation by admin/HR
            message = f"Your leave request for {leave_request.leave_type.name} from {leave_request.start_date} to {leave_request.end_date} has been cancelled by {request.user.username}."
            create_notification(leave_request.employee, message, "Cancelled", link=f"/api/leave-requests/{leave_request.id}/")

            return Response({'status': 'leave request cancelled by admin/HR'}, status=status.HTTP_200_OK)
        return Response({'status': 'Leave request cannot be cancelled'}, status=status.HTTP_400_BAD_REQUEST)


