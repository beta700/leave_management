
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Role

class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Custom fields", {"fields": ("role", "manager")}),)
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "role",
        "manager",
    )
    list_filter = ("is_staff", "is_superuser", "is_active", "role")

admin.site.register(User, CustomUserAdmin)
admin.site.register(Role)


