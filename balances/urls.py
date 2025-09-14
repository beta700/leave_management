
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import LeaveBalanceViewSet

router = DefaultRouter()
router.register(r"balances", LeaveBalanceViewSet)

urlpatterns = [
    path("", include(router.urls)),
]


