
from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import User

class LeaveType(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name=_("Leave Type Name"))
    is_paid = models.BooleanField(default=True, verbose_name=_("Is Paid"))
    is_accumulative = models.BooleanField(default=True, verbose_name=_("Is Accumulative"))
    max_days_per_year = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name=_("Max Days Per Year"))
    requires_document = models.BooleanField(default=False, verbose_name=_("Requires Document"))
    is_active = models.BooleanField(default=True, verbose_name=_("Is Active"))

    class Meta:
        verbose_name = _("Leave Type")
        verbose_name_plural = _("Leave Types")

    def __str__(self):
        return self.name

class LeaveRequest(models.Model):
    STATUS_CHOICES = [
        ("Pending", _("Pending")),
        ("Approved", _("Approved")),
        ("Rejected", _("Rejected")),
        ("Cancelled", _("Cancelled")),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name="leave_requests", verbose_name=_("Employee"))
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, verbose_name=_("Leave Type"))
    start_date = models.DateField(verbose_name=_("Start Date"))
    end_date = models.DateField(verbose_name=_("End Date"))
    num_days = models.DecimalField(max_digits=5, decimal_places=2, verbose_name=_("Number of Days"))
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="Pending", verbose_name=_("Status"))
    reason = models.TextField(blank=True, verbose_name=_("Reason"))
    manager_comment = models.TextField(blank=True, verbose_name=_("Manager Comment"))
    document = models.FileField(upload_to="leave_documents/", null=True, blank=True, verbose_name=_("Document"))
    submitted_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Submitted At"))
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_requests", verbose_name=_("Approved By"))
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name=_("Approved At"))

    class Meta:
        verbose_name = _("Leave Request")
        verbose_name_plural = _("Leave Requests")
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.employee.username} - {self.leave_type.name} ({self.status})"


