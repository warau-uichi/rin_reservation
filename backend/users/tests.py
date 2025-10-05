from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken
from unittest.mock import patch, MagicMock
import json
import jwt
from django.conf import settings

from .services import LineAuthService
from staff.models import Staff, StaffRole
from salons.models import Salon

User = get_user_model()


class StaffLoginTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.login_url = reverse('users:staff-login')
        self.salon = Salon.objects.create(name='ログインテストサロン')

        self.staff_user = User.objects.create_user(
            username='staff_user',
            password='password123',
            display_name='スタッフユーザー',
            email='staff@example.com',
            registration_source='staff',
            line_user_id='staff_test_user'
        )
        self.staff_user.is_staff = True
        self.staff_user.save(update_fields=['is_staff'])
        Staff.objects.create(
            salon=self.salon,
            user=self.staff_user,
            name='スタッフユーザー',
            email='staff@example.com',
            role=StaffRole.STAFF.value,
        )

        self.non_staff_user = User.objects.create_user(
            username='customer_user',
            password='password123',
            display_name='顧客ユーザー',
            email='customer@example.com',
            registration_source='line',
            line_user_id='line_customer_user'
        )

    def test_staff_login_success(self):
        response = self.client.post(self.login_url, {
            'username': 'staff_user',
            'password': 'password123'
        }, content_type='application/json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.json())
        self.assertIn('refresh', response.json())

    def test_staff_login_with_email(self):
        response = self.client.post(self.login_url, {
            'email': 'staff@example.com',
            'password': 'password123'
        }, content_type='application/json')

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.json())

    def test_staff_login_invalid_credentials(self):
        response = self.client.post(self.login_url, {
            'username': 'staff_user',
            'password': 'wrongpassword'
        }, content_type='application/json')

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_staff_login_non_staff_user(self):
        response = self.client.post(self.login_url, {
            'username': 'customer_user',
            'password': 'password123'
        }, content_type='application/json')

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)


class CustomerSearchApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.search_url = reverse('users:customer-search')
        self.salon = Salon.objects.create(name='検索テストサロン')

        self.admin_user = User.objects.create_user(
            username='search_admin',
            password='password123',
            email='search_admin@example.com',
            display_name='検索管理者',
            registration_source='staff',
            line_user_id='staff_placeholder_search_admin'
        )
        self.admin_user.is_staff = True
        self.admin_user.save(update_fields=['is_staff'])
        Staff.objects.create(
            salon=self.salon,
            user=self.admin_user,
            name='検索管理者',
            email='search_admin@example.com',
            role=StaffRole.ADMIN.value,
        )
        refresh = RefreshToken.for_user(self.admin_user)
        self.client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {str(refresh.access_token)}'

        self.customer1 = User.objects.create(
            display_name='田中 太郎',
            email='tanaka@example.com',
            phone='09012345678',
            registration_source='phone',
            line_user_id='customer_search_1'
        )
        self.customer2 = User.objects.create(
            display_name='佐藤 花子',
            email='sato@example.com',
            phone='08098765432',
            registration_source='line',
            line_user_id='customer_search_2'
        )
        self.staff_customer = User.objects.create(
            display_name='スタッフ ユーザー',
            email='staff_customer@example.com',
            registration_source='staff',
            line_user_id='staff_placeholder_customer'
        )
        Staff.objects.create(
            salon=self.salon,
            user=self.staff_customer,
            name='スタッフユーザー',
            email='staff_customer@example.com',
            role=StaffRole.STAFF.value,
        )

    def test_search_returns_matching_customer(self):
        response = self.client.get(self.search_url, {'query': '田中'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        results = response.json()
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['id'], str(self.customer1.id))

    def test_search_excludes_staff_users(self):
        response = self.client.get(self.search_url)
        ids = {item['id'] for item in response.json()}
        self.assertIn(str(self.customer1.id), ids)
        self.assertIn(str(self.customer2.id), ids)
        self.assertNotIn(str(self.staff_customer.id), ids)

    def test_search_requires_staff_permission(self):
        staff_header = self.client.defaults.pop('HTTP_AUTHORIZATION', None)
        non_staff_user = User.objects.create_user(
            username='nonstaff',
            password='password123',
            email='nonstaff@example.com',
            display_name='顧客ユーザー',
            registration_source='line',
            line_user_id='customer_nonstaff'
        )
        refresh = RefreshToken.for_user(non_staff_user)
        response = self.client.get(
            self.search_url,
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        if staff_header:
            self.client.defaults['HTTP_AUTHORIZATION'] = staff_header

    def test_search_limit_parameter(self):
        response = self.client.get(self.search_url, {'limit': '1'})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.json()), 1)

    def test_create_customer_success(self):
        payload = {
            'display_name': '新規顧客',
            'email': 'newcustomer@example.com',
            'phone': '07011112222',
            'password': 'customerPass123'
        }
        response = self.client.post(
            reverse('users:customer-create'),
            data=json.dumps(payload),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        data = response.json()
        self.assertEqual(data['display_name'], '新規顧客')
        self.assertEqual(data['email'], 'newcustomer@example.com')
        created_user = User.objects.get(email='newcustomer@example.com')
        self.assertEqual(created_user.registration_source, 'phone')
        self.assertTrue(created_user.check_password('customerPass123'))

    def test_create_customer_requires_contact(self):
        response = self.client.post(
            reverse('users:customer-create'),
            data=json.dumps({'display_name': '連絡先なし'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_customer_duplicate_email(self):
        response = self.client.post(
            reverse('users:customer-create'),
            data=json.dumps({'display_name': '重複', 'email': 'tanaka@example.com'}),
            content_type='application/json'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_customer_permission_denied_for_non_staff(self):
        self.client.defaults.pop('HTTP_AUTHORIZATION', None)
        non_staff_user = User.objects.create_user(
            username='nonstaff_create',
            password='password123',
            email='nonstaff_create@example.com',
            display_name='顧客ユーザー',
            registration_source='line',
            line_user_id='customer_nonstaff_create'
        )
        refresh = RefreshToken.for_user(non_staff_user)
        response = self.client.post(
            reverse('users:customer-create'),
            data=json.dumps({'display_name': '権限なし', 'email': 'noauth@example.com'}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {str(refresh.access_token)}'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.client.defaults['HTTP_AUTHORIZATION'] = f'Bearer {str(RefreshToken.for_user(self.admin_user).access_token)}'


class LineAuthenticationTestCase(TestCase):
    """Test cases for LINE authentication"""
    
    def setUp(self):
        self.client = Client()
        self.line_login_url = reverse('users:line-login')
        self.current_user_url = reverse('users:current-user')
        self.logout_url = reverse('users:logout')
        
        # Mock LINE profile data
        self.mock_line_profile = {
            'userId': 'U1234567890abcdef',
            'displayName': 'Test User',
            'pictureUrl': 'https://example.com/picture.jpg',
            'statusMessage': 'Hello World'
        }
    
    def test_user_model_creation(self):
        """Test User model creation with LINE data"""
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        self.assertEqual(user.line_user_id, 'U1234567890abcdef')
        self.assertEqual(user.display_name, 'Test User')
        self.assertEqual(user.registration_source, 'line')
        self.assertTrue(user.username.startswith('line_'))
        self.assertIsNotNone(user.id)
    
    def test_user_model_constraints(self):
        """Test User model constraints"""
        # Should be able to create user with line_user_id
        user1 = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User 1',
            registration_source='line'
        )
        self.assertIsNotNone(user1)
        
        # Should be able to create user with phone
        user2 = User.objects.create(
            phone='090-1234-5678',
            display_name='Test User 2',
            registration_source='phone'
        )
        self.assertIsNotNone(user2)
        
        # Should be able to create staff user without line_user_id or phone
        user3 = User.objects.create(
            display_name='Staff User',
            registration_source='staff',
            is_staff=True
        )
        self.assertIsNotNone(user3)
    
    @patch('users.services.requests.get')
    @patch('django.conf.settings.LINE_LOGIN_CHANNEL_ID', 'test_client_id')
    def test_line_auth_service_verify_token(self, mock_get):
        """Test LINE token verification with 2-step process"""
        # Mock successful token verification response with all required fields
        mock_verify_response = MagicMock()
        mock_verify_response.status_code = 200
        mock_verify_response.json.return_value = {
            'client_id': 'test_client_id',
            'expires_in': 3600,  # 1 hour
            'scope': 'profile'
        }
        
        # Mock successful profile response
        mock_profile_response = MagicMock()
        mock_profile_response.status_code = 200
        mock_profile_response.json.return_value = self.mock_line_profile
        
        # Configure mock to return different responses for different URLs
        def mock_get_side_effect(url, **kwargs):
            if 'verify' in url:
                return mock_verify_response
            elif 'profile' in url:
                return mock_profile_response
            return mock_profile_response
        
        mock_get.side_effect = mock_get_side_effect
        
        profile = LineAuthService.verify_line_token('mock_access_token')
        
        self.assertEqual(profile['userId'], 'U1234567890abcdef')
        self.assertEqual(profile['displayName'], 'Test User')
        
        # Verify both API calls were made
        self.assertEqual(mock_get.call_count, 2)
        
        # Check verify token call
        verify_call = mock_get.call_args_list[0]
        self.assertEqual(verify_call[0][0], LineAuthService.LINE_VERIFY_TOKEN_URL)
        
        # Check profile call
        profile_call = mock_get.call_args_list[1]
        self.assertEqual(profile_call[0][0], LineAuthService.LINE_PROFILE_API_URL)
    
    @patch('users.services.requests.get')
    def test_line_auth_service_invalid_token(self, mock_get):
        """Test LINE token verification with invalid token"""
        # Mock failed token verification response
        mock_response = MagicMock()
        mock_response.status_code = 401
        mock_response.text = 'Invalid token'
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception):
            LineAuthService.verify_line_token('invalid_token')
        
        # Should only call verify endpoint (not profile) when token is invalid
        mock_get.assert_any_call(
            LineAuthService.LINE_VERIFY_TOKEN_URL,
            params={'access_token': 'invalid_token'},
            timeout=10
        )
    
    @patch('users.services.requests.get')
    @patch('django.conf.settings.LINE_LOGIN_CHANNEL_ID', 'expected_client_id')
    def test_line_auth_service_wrong_client_id(self, mock_get):
        """Test LINE token verification with wrong client ID"""
        # Mock token verification response with wrong client_id
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'client_id': 'wrong_client_id',
            'expires_in': 3600,
            'scope': 'profile'
        }
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            LineAuthService.verify_line_token('mock_token')
        
        self.assertIn('Invalid LINE client ID', str(context.exception))
    
    @patch('users.services.requests.get')
    @patch('django.conf.settings.LINE_LOGIN_CHANNEL_ID', 'test_client_id')
    def test_line_auth_service_expired_token(self, mock_get):
        """Test LINE token verification with expired token"""
        # Mock token verification response with expired token
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'client_id': 'test_client_id',
            'expires_in': 0,  # Expired
            'scope': 'profile'
        }
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            LineAuthService.verify_line_token('expired_token')
        
        self.assertIn('LINE access token expired', str(context.exception))
    
    @patch('users.services.requests.get')
    @patch('django.conf.settings.LINE_LOGIN_CHANNEL_ID', 'test_client_id')
    def test_line_auth_service_insufficient_scope(self, mock_get):
        """Test LINE token verification with insufficient scope"""
        # Mock token verification response without profile scope
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'client_id': 'test_client_id',
            'expires_in': 3600,
            'scope': 'openid'  # Missing 'profile' scope
        }
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            LineAuthService.verify_line_token('limited_token')
        
        self.assertIn('Insufficient LINE permissions', str(context.exception))
    
    @patch('users.services.requests.get')
    @patch('django.conf.settings.LINE_LOGIN_CHANNEL_ID', None)
    def test_line_auth_service_missing_config(self, mock_get):
        """Test LINE token verification with missing configuration"""
        # Mock successful token verification response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'client_id': 'some_client_id',
            'expires_in': 3600,
            'scope': 'profile'
        }
        mock_get.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            LineAuthService.verify_line_token('mock_token')
        
        self.assertIn('LINE authentication not properly configured', str(context.exception))
    
    def test_get_or_create_user_new_user(self):
        """Test creating new user from LINE profile"""
        user = LineAuthService.get_or_create_user(self.mock_line_profile)
        
        self.assertEqual(user.line_user_id, 'U1234567890abcdef')
        self.assertEqual(user.display_name, 'Test User')
        self.assertEqual(user.registration_source, 'line')
        self.assertTrue(user.username.startswith('line_'))
    
    def test_get_or_create_user_existing_user(self):
        """Test getting existing user from LINE profile"""
        # Create existing user
        existing_user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Old Name',
            registration_source='line'
        )
        
        # Get user with updated profile
        updated_profile = self.mock_line_profile.copy()
        updated_profile['displayName'] = 'New Name'
        
        user = LineAuthService.get_or_create_user(updated_profile)
        
        # Should be the same user with updated name
        self.assertEqual(user.id, existing_user.id)
        self.assertEqual(user.display_name, 'New Name')
    
    @patch('users.services.LineAuthService.verify_line_token')
    def test_line_login_endpoint_success(self, mock_verify):
        """Test successful LINE login endpoint (now returns JWT tokens)"""
        mock_verify.return_value = self.mock_line_profile
        
        response = self.client.post(
            self.line_login_url,
            data=json.dumps({'access_token': 'mock_access_token'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        # JWT response format
        self.assertIn('access', response_data)
        self.assertIn('refresh', response_data)
        self.assertIn('user', response_data)
        
        # Verify user was created
        user = User.objects.get(line_user_id='U1234567890abcdef')
        self.assertEqual(user.display_name, 'Test User')
        
        # Verify JWT tokens are present
        self.assertTrue(response_data['access'])
        self.assertTrue(response_data['refresh'])
    
    def test_line_login_endpoint_invalid_data(self):
        """Test LINE login endpoint with invalid data"""
        response = self.client.post(
            self.line_login_url,
            data=json.dumps({}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
    
    def test_current_user_endpoint_authenticated(self):
        """Test current user endpoint with JWT authentication"""
        # Create user
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        # Generate JWT token
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        
        response = self.client.get(
            self.current_user_url,
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        self.assertEqual(response_data['id'], str(user.id))
        self.assertEqual(response_data['display_name'], 'Test User')
    
    def test_current_user_endpoint_unauthenticated(self):
        """Test current user endpoint without authentication"""
        response = self.client.get(self.current_user_url)
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_logout_endpoint(self):
        """Test JWT logout endpoint"""
        # Create user
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        # Generate JWT token
        refresh = RefreshToken.for_user(user)
        refresh_token = str(refresh)
        access_token = str(refresh.access_token)
        
        response = self.client.post(
            self.logout_url,
            data=json.dumps({'refresh': refresh_token}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Try to use the refresh token again (should fail)
        refresh_response = self.client.post(
            reverse('users:token-refresh'),
            data=json.dumps({'refresh': refresh_token}),
            content_type='application/json'
        )
        
        self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)


class UserModelTestCase(TestCase):
    """Test cases for User model"""
    
    def test_user_str_representation(self):
        """Test User model string representation"""
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        self.assertEqual(str(user), 'Test User')
    
    def test_user_save_method_username_generation(self):
        """Test User model save method generates username"""
        # Test LINE user
        user1 = User(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        user1.save()
        
        self.assertEqual(user1.username, 'line_U1234567890abcdef')
        
        # Test phone user
        user2 = User(
            phone='090-1234-5678',
            display_name='Phone User',
            registration_source='phone'
        )
        user2.save()
        
        self.assertEqual(user2.username, 'phone_090-1234-5678')
    
    def test_user_save_method_display_name_generation(self):
        """Test User model save method generates display_name"""
        user = User(
            line_user_id='U1234567890abcdef',
            first_name='John',
            last_name='Doe',
            registration_source='line'
        )
        user.save()
        
        self.assertEqual(user.display_name, 'John Doe')


class JWTAuthenticationTestCase(TestCase):
    """Test cases for JWT authentication"""
    
    def setUp(self):
        self.client = Client()
        self.line_login_url = reverse('users:line-login')
        self.current_user_url = reverse('users:current-user')
        self.logout_url = reverse('users:logout')
        self.token_refresh_url = reverse('users:token-refresh')
        self.token_verify_url = reverse('users:token-verify')
        
        # Mock LINE profile data
        self.mock_line_profile = {
            'userId': 'U1234567890abcdef',
            'displayName': 'Test User',
            'pictureUrl': 'https://example.com/picture.jpg',
            'statusMessage': 'Hello World'
        }
    
    @patch('users.services.LineAuthService.verify_line_token')
    def test_jwt_line_login_endpoint_success(self, mock_verify):
        """Test successful JWT LINE login endpoint"""
        mock_verify.return_value = self.mock_line_profile
        
        response = self.client.post(
            self.line_login_url,
            data=json.dumps({'access_token': 'mock_access_token'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        self.assertIn('access', response_data)
        self.assertIn('refresh', response_data)
        self.assertIn('user', response_data)
        
        # Verify user was created
        user = User.objects.get(line_user_id='U1234567890abcdef')
        self.assertEqual(user.display_name, 'Test User')
        
        # Verify JWT tokens are valid
        access_token = response_data['access']
        refresh_token = response_data['refresh']
        
        # Decode and verify access token
        decoded_access = jwt.decode(
            access_token, 
            settings.SECRET_KEY, 
            algorithms=['HS256']
        )
        self.assertEqual(decoded_access['user_id'], str(user.id))
        
        # Verify refresh token
        refresh_obj = RefreshToken(refresh_token)
        self.assertEqual(refresh_obj['user_id'], str(user.id))
    
    def test_jwt_current_user_endpoint_authenticated(self):
        """Test current user endpoint with JWT authentication"""
        # Create user
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        # Generate JWT token
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        
        response = self.client.get(
            self.current_user_url,
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        self.assertEqual(response_data['id'], str(user.id))
        self.assertEqual(response_data['display_name'], 'Test User')
    
    def test_jwt_token_refresh_endpoint(self):
        """Test JWT token refresh endpoint"""
        # Create user
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        # Generate JWT token
        refresh = RefreshToken.for_user(user)
        refresh_token = str(refresh)
        
        response = self.client.post(
            self.token_refresh_url,
            data=json.dumps({'refresh': refresh_token}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        response_data = response.json()
        self.assertIn('access', response_data)
        self.assertIn('refresh', response_data)
        
        # Verify new tokens are valid
        new_access_token = response_data['access']
        decoded_access = jwt.decode(
            new_access_token, 
            settings.SECRET_KEY, 
            algorithms=['HS256']
        )
        self.assertEqual(decoded_access['user_id'], str(user.id))
    
    def test_jwt_token_verify_endpoint(self):
        """Test JWT token verify endpoint"""
        # Create user
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        # Generate JWT token
        refresh = RefreshToken.for_user(user)
        access_token = str(refresh.access_token)
        
        response = self.client.post(
            self.token_verify_url,
            data=json.dumps({'token': access_token}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
    
    def test_jwt_token_verify_endpoint_invalid_token(self):
        """Test JWT token verify endpoint with invalid token"""
        response = self.client.post(
            self.token_verify_url,
            data=json.dumps({'token': 'invalid_token'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
    
    def test_jwt_logout_endpoint(self):
        """Test JWT logout endpoint"""
        # Create user
        user = User.objects.create(
            line_user_id='U1234567890abcdef',
            display_name='Test User',
            registration_source='line'
        )
        
        # Generate JWT token
        refresh = RefreshToken.for_user(user)
        refresh_token = str(refresh)
        access_token = str(refresh.access_token)
        
        # Logout
        response = self.client.post(
            self.logout_url,
            data=json.dumps({'refresh': refresh_token}),
            content_type='application/json',
            HTTP_AUTHORIZATION=f'Bearer {access_token}'
        )
        
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Try to use the refresh token again (should fail)
        refresh_response = self.client.post(
            self.token_refresh_url,
            data=json.dumps({'refresh': refresh_token}),
            content_type='application/json'
        )
        
        self.assertEqual(refresh_response.status_code, status.HTTP_401_UNAUTHORIZED)
    
