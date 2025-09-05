#!/usr/bin/env python
"""
Integration test for LINE authentication
This script tests the complete authentication flow
"""

import os
import sys
import django
import requests
import json
from unittest.mock import patch, MagicMock

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acupuncture_booking.settings')
django.setup()

from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from users.services import LineAuthService

User = get_user_model()


def test_line_authentication_flow():
    """Test complete LINE authentication flow"""
    print("🧪 Testing LINE Authentication Flow...")
    
    # Mock LINE profile data
    mock_line_profile = {
        'userId': 'U1234567890abcdef',
        'displayName': 'Integration Test User',
        'pictureUrl': 'https://example.com/picture.jpg',
        'statusMessage': 'Testing'
    }
    
    client = Client()
    
    # Test 1: LINE Login with mocked LINE API
    print("1. Testing LINE Login...")
    
    with patch('users.services.requests.get') as mock_get:
        # Mock successful LINE API response
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_line_profile
        mock_get.return_value = mock_response
        
        response = client.post(
            '/api/v1/auth/line-login/',
            data=json.dumps({'access_token': 'mock_access_token'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.content}"
        
        response_data = response.json()
        assert 'token' in response_data, "Token not in response"
        assert 'user' in response_data, "User not in response"
        
        token = response_data['token']
        user_data = response_data['user']
        
        print(f"   ✅ Login successful, token: {token[:10]}...")
        print(f"   ✅ User created: {user_data['display_name']}")
    
    # Test 2: Access protected endpoint with token
    print("2. Testing protected endpoint access...")
    
    response = client.get(
        '/api/v1/auth/me/',
        HTTP_AUTHORIZATION=f'Token {token}'
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    user_profile = response.json()
    assert user_profile['display_name'] == 'Integration Test User'
    assert user_profile['line_user_id'] == 'U1234567890abcdef'
    
    print(f"   ✅ Profile retrieved: {user_profile['display_name']}")
    
    # Test 3: Logout
    print("3. Testing logout...")
    
    response = client.post(
        '/api/v1/auth/logout/',
        HTTP_AUTHORIZATION=f'Token {token}'
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    
    print("   ✅ Logout successful")
    
    # Test 4: Verify token is invalidated
    print("4. Testing token invalidation...")
    
    response = client.get(
        '/api/v1/auth/me/',
        HTTP_AUTHORIZATION=f'Token {token}'
    )
    
    assert response.status_code == 401, f"Expected 401, got {response.status_code}"
    
    print("   ✅ Token invalidated successfully")
    
    # Test 5: Verify user exists in database
    print("5. Testing database state...")
    
    user = User.objects.get(line_user_id='U1234567890abcdef')
    assert user.display_name == 'Integration Test User'
    assert user.registration_source == 'line'
    assert user.username == 'line_U1234567890abcdef'
    
    print(f"   ✅ User persisted in database: {user}")
    
    # Test 6: Test existing user login
    print("6. Testing existing user login...")
    
    with patch('users.services.requests.get') as mock_get:
        # Mock successful LINE API response with updated display name
        updated_profile = mock_line_profile.copy()
        updated_profile['displayName'] = 'Updated Test User'
        
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = updated_profile
        mock_get.return_value = mock_response
        
        response = client.post(
            '/api/v1/auth/line-login/',
            data=json.dumps({'access_token': 'mock_access_token_2'}),
            content_type='application/json'
        )
        
        assert response.status_code == 200
        
        response_data = response.json()
        user_data = response_data['user']
        
        # Should be same user with updated name
        assert user_data['id'] == str(user.id)
        assert user_data['display_name'] == 'Updated Test User'
        
        print(f"   ✅ Existing user login with updated profile: {user_data['display_name']}")
    
    print("\n🎉 All tests passed! LINE authentication is working correctly.")
    
    # Cleanup
    User.objects.filter(line_user_id='U1234567890abcdef').delete()
    print("🧹 Cleanup completed.")


def test_user_model_functionality():
    """Test User model specific functionality"""
    print("\n🧪 Testing User Model Functionality...")
    
    # Test 1: LINE user creation
    print("1. Testing LINE user creation...")
    
    line_user = User.objects.create(
        line_user_id='U_test_line_user',
        display_name='LINE Test User',
        registration_source='line'
    )
    
    assert line_user.username == 'line_U_test_line_user'
    assert str(line_user) == 'LINE Test User'
    
    print(f"   ✅ LINE user created: {line_user}")
    
    # Test 2: Phone user creation
    print("2. Testing phone user creation...")
    
    phone_user = User.objects.create(
        phone='090-1234-5678',
        display_name='Phone Test User',
        registration_source='phone'
    )
    
    assert phone_user.username == 'phone_090-1234-5678'
    assert str(phone_user) == 'Phone Test User'
    
    print(f"   ✅ Phone user created: {phone_user}")
    
    # Test 3: Staff user creation
    print("3. Testing staff user creation...")
    
    staff_user = User.objects.create(
        display_name='Staff Test User',
        registration_source='staff',
        is_staff=True,
        email='staff@example.com'
    )
    
    assert staff_user.is_staff == True
    assert str(staff_user) == 'Staff Test User'
    
    print(f"   ✅ Staff user created: {staff_user}")
    
    # Test 4: Display name generation from first/last name
    print("4. Testing display name generation...")
    
    name_user = User(
        line_user_id='U_name_test',
        first_name='John',
        last_name='Doe',
        registration_source='line'
    )
    name_user.save()
    
    assert name_user.display_name == 'John Doe'
    
    print(f"   ✅ Display name generated: {name_user.display_name}")
    
    print("\n🎉 User model tests passed!")
    
    # Cleanup
    User.objects.filter(line_user_id__startswith='U_test').delete()
    User.objects.filter(phone='090-1234-5678').delete()
    User.objects.filter(email='staff@example.com').delete()
    print("🧹 Cleanup completed.")


if __name__ == '__main__':
    try:
        test_line_authentication_flow()
        test_user_model_functionality()
        print("\n✨ All integration tests completed successfully!")
    except Exception as e:
        print(f"\n❌ Integration test failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)