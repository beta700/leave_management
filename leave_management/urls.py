
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from core.dashboard_views import DashboardView, login_view

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/auth/", include("core.urls")),
    path("api/", include("leaves.urls")),
    path("api/", include("balances.urls")),
    path("api/", include("notifications.urls")),
    path("api/", include("reports.urls")),
    path("login/", login_view, name="login"),
    path("dashboard/", DashboardView.as_view(), name="dashboard"),
    path("", RedirectView.as_view(pattern_name='dashboard'), name='home'), # Redirect root to dashboard
]


