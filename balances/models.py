
from django.db import models
from django.utils.translation import gettext_lazy as _
from core.models import User
from leaves.models import LeaveType

class LeaveBalance(models.Model):
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name="leave_balances", verbose_name=_("Employee"))
    leave_type = models.ForeignKey(LeaveType, on_delete=models.PROTECT, verbose_name=_("Leave Type"))
    year = models.IntegerField(verbose_name=_("Year"))
    allocated_days = models.DecimalField(max_digits=5, decimal_places=2, verbose_name=_("Allocated Days"))
    used_days = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name=_("Used Days"))
    last_updated = models.DateTimeField(auto_now=True, verbose_name=_("Last Updated"))

    class Meta:
        unique_together = ("employee", "leave_type", "year")
        verbose_name = _("Leave Balance")
        verbose_name_plural = _("Leave Balances")

    def __str__(self):
        return f"{self.employee.username} - {self.leave_type.name} ({self.year})"

    @property
    def remaining_days(self):
        return self.allocated_days - self.used_days


