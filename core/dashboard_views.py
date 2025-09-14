
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import TemplateView
from leaves.models import LeaveRequest
from balances.models import LeaveBalance
from notifications.models import Notification
from core.models import Role, User
from django.contrib.auth import authenticate, login
from django.utils import timezone
from django.utils.decorators import method_decorator

@method_decorator(login_required, name='dispatch')
class DashboardView(TemplateView):
    template_name = 'dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context['user_role'] = user.role.name if user.role else 'Employee'

        if user.role and user.role.name == 'Employee':
            context['my_leave_requests'] = LeaveRequest.objects.filter(employee=user).order_by('-submitted_at')[:5]
            context['my_leave_balances'] = LeaveBalance.objects.filter(employee=user, year=timezone.now().year)
            context['my_notifications'] = Notification.objects.filter(recipient=user, is_read=False).order_by('-created_at')[:5]
        elif user.role and user.role.name == 'Manager':
            subordinates = User.objects.filter(manager=user)
            context['team_leave_requests'] = LeaveRequest.objects.filter(employee__in=subordinates, status='Pending').order_by('-submitted_at')[:5]
            context['my_notifications'] = Notification.objects.filter(recipient=user, is_read=False).order_by('-created_at')[:5]
        elif user.role and user.role.name == 'HR':
            context['pending_leave_requests'] = LeaveRequest.objects.filter(status='Pending').order_by('-submitted_at')[:5]
            context['my_notifications'] = Notification.objects.filter(recipient=user, is_read=False).order_by('-created_at')[:5]
        elif user.is_superuser or (user.role and user.role.name == 'Admin'):
            context['total_users'] = User.objects.count()
            context['total_pending_requests'] = LeaveRequest.objects.filter(status='Pending').count()
            context['my_notifications'] = Notification.objects.filter(recipient=user, is_read=False).order_by('-created_at')[:5]

        return context

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect(request.GET.get('next', 'dashboard'))
        else:
            return render(request, 'login.html', {'error_message': 'Invalid username or password.'})
    return render(request, 'login.html')


