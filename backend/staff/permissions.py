from rest_framework.permissions import BasePermission

from .models import StaffGroup


class IsStaffMember(BasePermission):
    """Allow access to authenticated users who belong to staff groups."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return StaffGroup.user_in_staff_groups(user)


class IsStaffAdmin(IsStaffMember):
    """Restrict access to staff admin group or superusers."""

    ADMIN_GROUP = StaffGroup.ADMIN.value

    def has_permission(self, request, view):
        base = super().has_permission(request, view)
        if not base:
            return False
        user = request.user
        if user.is_superuser:
            return True
        return StaffGroup.user_in_group(user, StaffGroup.ADMIN)
