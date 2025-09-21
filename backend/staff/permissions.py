from rest_framework.permissions import BasePermission

from .models import StaffGroup


def _user_in_group(user, group_name: str) -> bool:
    """Return True if the user belongs to the specified Django auth group."""
    return user.groups.filter(name=group_name).exists()


def _user_in_any_staff_group(user) -> bool:
    """Return True if the user belongs to any staff-related group."""
    return user.groups.filter(name__in={group.value for group in StaffGroup}).exists()


class IsStaffMember(BasePermission):
    """Allow access to authenticated users who belong to staff groups."""

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser:
            return True
        return _user_in_any_staff_group(user)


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
        return _user_in_group(user, self.ADMIN_GROUP)
