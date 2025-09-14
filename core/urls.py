
from django.urls import path
from rest_framework.authtoken.views import obtain_auth_token
from .views import (
    UserListCreateView,
    UserRetrieveUpdateDestroyView,
    RoleListView,
    RegisterView,
    LoginView,
    LogoutView,
    CurrentUserView,
)

urlpatterns = [
    path("users/", UserListCreateView.as_view(), name="user-list-create"),
    path("users/<int:pk>/", UserRetrieveUpdateDestroyView.as_view(), name="user-retrieve-update-destroy"),
    path("roles/", RoleListView.as_view(), name="role-list"),
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("me/", CurrentUserView.as_view(), name="current-user"),
]


