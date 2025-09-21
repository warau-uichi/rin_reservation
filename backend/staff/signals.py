from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Staff, StaffGroup, StaffRole


def _ensure_group(name: str) -> Group:
    group, _ = Group.objects.get_or_create(name=name)
    return group


@receiver(post_save, sender=Staff)
def sync_staff_user(sender, instance: Staff, **kwargs):
    user = instance.user
    if not user:
        return

    try:
        target_group = StaffGroup.ADMIN if instance.role == StaffRole.ADMIN.value else StaffGroup.MEMBER
    except ValueError:
        return

    # Remove user from managed staff groups before assigning new one
    managed_group_names = [group.value for group in StaffGroup]
    groups_to_remove = Group.objects.filter(name__in=managed_group_names)
    if groups_to_remove.exists():
        user.groups.remove(*groups_to_remove)

    group_instance = _ensure_group(target_group.value)
    user.groups.add(group_instance)

    should_be_superuser = instance.role == StaffRole.ADMIN.value
    should_be_staff = True
    fields_to_update = []

    if user.is_superuser != should_be_superuser:
        user.is_superuser = should_be_superuser
        fields_to_update.append('is_superuser')
    if user.is_staff != should_be_staff:
        user.is_staff = should_be_staff
        fields_to_update.append('is_staff')
    if user.registration_source != 'staff':
        user.registration_source = 'staff'
        fields_to_update.append('registration_source')

    if fields_to_update:
        user.save(update_fields=fields_to_update)
