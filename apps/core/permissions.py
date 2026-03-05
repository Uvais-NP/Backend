from rest_framework import permissions

class IsHR(permissions.BasePermission):
    """
    Allows access only to HR users.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'HR')

class IsHRorReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow HR users to edit objects.
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return bool(request.user and request.user.is_authenticated and request.user.role == 'HR')
