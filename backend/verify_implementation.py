#!/usr/bin/env python
"""
Simple verification script for LINE authentication implementation
"""

import os
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'acupuncture_booking.settings')
django.setup()

from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token
from users.services import LineAuthService
from users.serializers import UserSerializer, LineLoginSerializer

User = get_user_model()

def verify_implementation():
    """Verify that all components are properly implemented"""
    print("🔍 Verifying LINE Authentication Implementation...")
    
    # Test 1: User model
    print("1. Testing User model...")
    try:
        # Create a test user
        user = User(
            line_user_id='U_test_verification',
            display_name='Test User',
            registration_source='line'
        )
        user.save()
        
        assert user.username == 'line_U_test_verification'
        assert str(user) == 'Test User'
        
        print("   ✅ User model working correctly")
        
        # Cleanup
        user.delete()
        
    except Exception as e:
        print(f"   ❌ User model error: {e}")
        return False
    
    # Test 2: Serializers
    print("2. Testing serializers...")
    try:
        # Test LineLoginSerializer
        login_data = {'access_token': 'test_token'}
        login_serializer = LineLoginSerializer(data=login_data)
        assert login_serializer.is_valid()
        
        # Test UserSerializer
        user = User.objects.create(
            line_user_id='U_test_serializer',
            display_name='Serializer Test',
            registration_source='line'
        )
        
        user_serializer = UserSerializer(user)
        data = user_serializer.data
        
        assert 'id' in data
        assert 'display_name' in data
        assert 'line_user_id' in data
        
        print("   ✅ Serializers working correctly")
        
        # Cleanup
        user.delete()
        
    except Exception as e:
        print(f"   ❌ Serializer error: {e}")
        return False
    
    # Test 3: LineAuthService
    print("3. Testing LineAuthService...")
    try:
        # Test get_or_create_user
        line_profile = {
            'userId': 'U_test_service',
            'displayName': 'Service Test User'
        }
        
        user = LineAuthService.get_or_create_user(line_profile)
        assert user.line_user_id == 'U_test_service'
        assert user.display_name == 'Service Test User'
        
        # Test that it gets existing user
        user2 = LineAuthService.get_or_create_user(line_profile)
        assert user.id == user2.id
        
        print("   ✅ LineAuthService working correctly")
        
        # Cleanup
        user.delete()
        
    except Exception as e:
        print(f"   ❌ LineAuthService error: {e}")
        return False
    
    # Test 4: Token creation
    print("4. Testing token authentication...")
    try:
        user = User.objects.create(
            line_user_id='U_test_token',
            display_name='Token Test',
            registration_source='line'
        )
        
        token, created = Token.objects.get_or_create(user=user)
        assert token.key is not None
        assert len(token.key) == 40  # Django token length
        
        print("   ✅ Token authentication working correctly")
        
        # Cleanup
        token.delete()
        user.delete()
        
    except Exception as e:
        print(f"   ❌ Token authentication error: {e}")
        return False
    
    print("\n🎉 All verification tests passed!")
    print("✨ LINE Authentication implementation is working correctly!")
    return True

if __name__ == '__main__':
    try:
        success = verify_implementation()
        if not success:
            sys.exit(1)
    except Exception as e:
        print(f"\n❌ Verification failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)