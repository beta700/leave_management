
from rest_framework import permissions

class IsAdminOrHR(permissions.BasePermission):
    """Allows access only to admin or HR users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and \
               (request.user.is_superuser or request.user.role.name in ["Admin", "HR"])

class IsManagerOrAdminOrHR(permissions.BasePermission):
    """Allows access only to manager, admin or HR users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and \
               (request.user.is_superuser or request.user.role.name in ["Admin", "HR", "Manager"])

class IsEmployeeOrManagerOrHR(permissions.BasePermission):
    """Allows access only to employee, manager, admin or HR users."""
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and \
               (request.user.is_superuser or request.user.role.name in ["Admin", "HR", "Manager", "Employee"])

class IsOwnerOrAdminOrHR(permissions.BasePermission):
    """Object-level permission to allow owners of an object to edit it. Also allows admin and HR."""

    def has_object_permission(self, request, view, obj):
        # Read permissions are allowed to any request, so we'll always allow GET, HEAD or OPTIONS requests.
        if request.method in permissions.SAFE_METHODS:
            return True

        # Write permissions are only allowed to the owner of the snippet.
        return (obj.employee == request.user) or \
               (request.user.is_superuser or request.user.role.name in ["Admin", "HR"])


