from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions
from django.db.models import Sum, Count
from leaves.models import LeaveRequest
from balances.models import LeaveBalance
from core.models import User
from core.permissions import IsAdminOrHR
from datetime import datetime

class EmployeeLeaveSummaryReport(APIView):
    permission_classes = [IsAdminOrHR]

    def get(self, request, format=None):
        year = request.query_params.get("year", datetime.now().year)
        summary = LeaveBalance.objects.filter(year=year).values("employee__username", "leave_type__name").annotate(
            allocated=Sum("allocated_days"),
            used=Sum("used_days"),
            remaining=Sum("allocated_days") - Sum("used_days")
        ).order_by("employee__username", "leave_type__name")

        return Response(summary, status=status.HTTP_200_OK)

class TeamLeaveCalendarReport(APIView):
    permission_classes = [IsAdminOrHR]

    def get(self, request, format=None):
        start_date_str = request.query_params.get("start_date")
        end_date_str = request.query_params.get("end_date")

        if not start_date_str or not end_date_str:
            return Response({"detail": "start_date and end_date are required query parameters."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            start_date = datetime.strptime(start_date_str, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date_str, "%Y-%m-%d").date()
        except ValueError:
            return Response({"detail": "Invalid date format. Use YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)

        team_leaves = LeaveRequest.objects.filter(
            status="Approved",
            start_date__lte=end_date,
            end_date__gte=start_date
        ).values(
            "employee__username",
            "leave_type__name",
            "start_date",
            "end_date"
        ).order_by("start_date")

        return Response(team_leaves, status=status.HTTP_200_OK)


