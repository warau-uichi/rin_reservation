from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from rest_framework.test import APIRequestFactory

from .models import Staff, StaffRole, StaffGroup
from .permissions import IsStaffMember, IsStaffAdmin


class StaffSignalsTestCase(TestCase):
    def setUp(self):
        self.User = get_user_model()

    def test_staff_admin_assignment_sets_group_and_flags(self):
        # NOTE: line_user_id は暫定値。Staff 登録時に User を自動生成する実装では
        # 安定的に生成されるよう管理画面/セットアップ側で統一する
        user = self.User.objects.create_user(
            username='admin_user',
            password='password123',
            display_name='管理者',
            line_user_id='staff_placeholder_admin',
        )

        Staff.objects.create(
            user=user,
            name='管理者スタッフ',
            email='admin@example.com',
            role=StaffRole.ADMIN.value,
        )

        admin_group = Group.objects.get(name=StaffGroup.ADMIN.value)
        self.assertTrue(user.groups.filter(id=admin_group.id).exists())
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertEqual(user.registration_source, 'staff')

    def test_staff_role_change_switches_group_and_superuser_flag(self):
        user = self.User.objects.create_user(
            username='staff_user',
            password='password123',
            display_name='スタッフ',
            line_user_id='staff_placeholder_initial',
        )

        staff = Staff.objects.create(
            user=user,
            name='テストスタッフ',
            email='staff@example.com',
            role=StaffRole.ADMIN.value,
        )

        # Ensure admin setup succeeded
        self.assertTrue(user.groups.filter(name=StaffGroup.ADMIN.value).exists())
        self.assertTrue(user.is_superuser)

        # Change role to staff and save
        staff.role = StaffRole.STAFF.value
        staff.save()

        self.assertFalse(user.groups.filter(name=StaffGroup.ADMIN.value).exists())
        self.assertTrue(user.groups.filter(name=StaffGroup.MEMBER.value).exists())
        self.assertFalse(user.is_superuser)
        self.assertTrue(user.is_staff)


class StaffPermissionsTestCase(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.factory = APIRequestFactory()
        self.member_group, _ = Group.objects.get_or_create(name=StaffGroup.MEMBER.value)
        self.admin_group, _ = Group.objects.get_or_create(name=StaffGroup.ADMIN.value)

    def _make_request(self, user):
        request = self.factory.get('/')
        request.user = user
        return request

    def test_is_staff_member_allows_staff_group(self):
        user = self.User.objects.create_user(
            username='member', password='password123', display_name='スタッフ', line_user_id='staff_placeholder_member')
        user.groups.add(self.member_group)

        permission = IsStaffMember()
        request = self._make_request(user)

        self.assertTrue(permission.has_permission(request, None))

    def test_is_staff_member_rejects_non_staff(self):
        user = self.User.objects.create_user(
            username='non_member', password='password123', display_name='顧客', line_user_id='staff_placeholder_nonmember')

        permission = IsStaffMember()
        request = self._make_request(user)

        self.assertFalse(permission.has_permission(request, None))

    def test_is_staff_admin_requires_admin_group(self):
        user = self.User.objects.create_user(
            username='admin_member', password='password123', display_name='管理', line_user_id='staff_placeholder_admin_member')
        user.groups.add(self.member_group)

        permission = IsStaffAdmin()
        request = self._make_request(user)

        self.assertFalse(permission.has_permission(request, None))

        user.groups.add(self.admin_group)
        self.assertTrue(permission.has_permission(request, None))

    def test_permissions_allow_superuser(self):
        user = self.User.objects.create_superuser(
            username='super', password='password123', email='super@example.com')

        member_permission = IsStaffMember()
        admin_permission = IsStaffAdmin()
        request = self._make_request(user)

        self.assertTrue(member_permission.has_permission(request, None))
        self.assertTrue(admin_permission.has_permission(request, None))
