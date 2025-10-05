from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse
from rest_framework.test import APIRequestFactory, APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Staff, StaffRole, StaffGroup
from .permissions import IsStaffMember, IsStaffAdmin
from salons.models import Salon


class StaffSignalsTestCase(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.salon = Salon.objects.create(name='テストサロン')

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
            salon=self.salon,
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
            salon=self.salon,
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
        self.salon = Salon.objects.create(name='テストサロン')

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


class StaffCRUDAPITests(TestCase):
    def setUp(self):
        self.User = get_user_model()
        self.client = APIClient()
        self.salon = Salon.objects.create(name='テストサロン')

        self.admin_user = self.User.objects.create_user(
            username='staff_admin',
            password='password123',
            email='admin_staff@example.com',
            display_name='スタッフ管理者',
            registration_source='staff',
            line_user_id='staff_placeholder_admin_api'
        )
        self.admin_user.is_staff = True
        self.admin_user.save(update_fields=['is_staff'])

        self.admin_staff = Staff.objects.create(
            salon=self.salon,
            user=self.admin_user,
            name='スタッフ管理者',
            email='admin_staff@example.com',
            role=StaffRole.ADMIN.value,
        )

        refresh = RefreshToken.for_user(self.admin_user)
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')

        self.staff_list_url = reverse('staff:staff-list-create')

    def test_create_staff_creates_user_and_staff(self):
        payload = {
            'name': '新規スタッフ',
            'email': 'newstaff@example.com',
            'role': StaffRole.STAFF.value,
            'is_active': True,
            'display_name': '新規スタッフ表示名',
            'password': 'password123',
            'salon': str(self.salon.id),
        }

        response = self.client.post(self.staff_list_url, payload, format='json')
        self.assertEqual(response.status_code, 201)

        staff_qs = Staff.objects.filter(email='newstaff@example.com')
        self.assertTrue(staff_qs.exists())
        new_staff = staff_qs.first()
        self.assertIsNotNone(new_staff.user)
        self.assertEqual(new_staff.user.email, 'newstaff@example.com')
        self.assertTrue(new_staff.user.is_staff)

    def test_update_staff_syncs_user_information(self):
        staff_user = self.User.objects.create_user(
            username='update_staff',
            password='password123',
            email='update_staff@example.com',
            display_name='更新前表示名',
            registration_source='staff',
            line_user_id='staff_placeholder_update'
        )
        staff_user.is_staff = True
        staff_user.save(update_fields=['is_staff'])

        staff = Staff.objects.create(
            salon=self.salon,
            user=staff_user,
            name='更新対象スタッフ',
            email='update_staff@example.com',
            role=StaffRole.STAFF.value,
        )

        detail_url = reverse('staff:staff-detail', args=[staff.id])
        payload = {
            'email': 'updated_staff@example.com',
            'role': StaffRole.ADMIN.value,
            'display_name': '更新後表示名',
            'salon': str(self.salon.id),
        }

        response = self.client.patch(detail_url, payload, format='json')
        self.assertEqual(response.status_code, 200)

        staff.refresh_from_db()
        staff_user.refresh_from_db()
        self.assertEqual(staff.email, 'updated_staff@example.com')
        self.assertEqual(staff_user.email, 'updated_staff@example.com')
        self.assertEqual(staff_user.display_name, '更新後表示名')
        self.assertTrue(staff_user.groups.filter(name=StaffGroup.ADMIN.value).exists())

    def test_delete_staff_soft_deletes(self):
        staff_user = self.User.objects.create_user(
            username='delete_staff',
            password='password123',
            email='delete_staff@example.com',
            display_name='削除対象',
            registration_source='staff',
            line_user_id='staff_placeholder_delete'
        )
        staff_user.is_staff = True
        staff_user.save(update_fields=['is_staff'])

        staff = Staff.objects.create(
            salon=self.salon,
            user=staff_user,
            name='削除対象スタッフ',
            email='delete_staff@example.com',
            role=StaffRole.STAFF.value,
        )

        detail_url = reverse('staff:staff-detail', args=[staff.id])
        response = self.client.delete(detail_url)
        self.assertEqual(response.status_code, 204)

        staff.refresh_from_db()
        staff_user.refresh_from_db()
        self.assertFalse(staff.is_active)
        self.assertFalse(staff_user.is_active)
