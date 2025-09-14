
from django.urls import path
from .views import EmployeeLeaveSummaryReport, TeamLeaveCalendarReport

urlpatterns = [
    path("reports/employee-leave-summary/", EmployeeLeaveSummaryReport.as_view(), name="employee-leave-summary"),
    path("reports/team-leave-calendar/", TeamLeaveCalendarReport.as_view(), name="team-leave-calendar"),
]


