import requests
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
import logging

User = get_user_model()
logger = logging.getLogger(__name__)


class LineAuthService:
    """
    Service class for LINE authentication
    """
    
    LINE_PROFILE_API_URL = "https://api.line.me/v2/profile"
    LINE_VERIFY_TOKEN_URL = "https://api.line.me/oauth2/v2.1/verify"
    
    @classmethod
    def verify_line_token(cls, access_token):
        """
        Verify LINE access token and get user profile
        Following LINE official documentation:
        1. First verify the access token using /oauth2/v2.1/verify
        2. Then get user profile using /v2/profile
        """
        try:
            headers = {
                'Authorization': f'Bearer {access_token}',  # used for profile API call
                'Content-Type': 'application/json'
            }
            
            # Step 1: Verify the access token
            logger.info("Verifying LINE access token")
            # LINE verify API expects access_token as a query parameter
            verify_response = requests.get(
                cls.LINE_VERIFY_TOKEN_URL,
                params={"access_token": access_token},
                timeout=10,
            )
            
            if verify_response.status_code != 200:
                logger.error(f"LINE token verification failed: {verify_response.status_code} - {verify_response.text}")
                raise AuthenticationFailed("Invalid LINE access token")
            
            # Check token verification response
            verify_data = verify_response.json()
            
            # Validate client_id matches our expected LINE Login channel ID
            expected_client_id = settings.LINE_LOGIN_CHANNEL_ID
            if not expected_client_id:
                logger.error("LINE_LOGIN_CHANNEL_ID not configured in settings")
                raise AuthenticationFailed("LINE authentication not properly configured")
            
            if verify_data.get('client_id') != expected_client_id:
                logger.error(f"Client ID mismatch. Expected: {expected_client_id}, Got: {verify_data.get('client_id')}")
                raise AuthenticationFailed("Invalid LINE client ID")
            
            # Check token expiration
            expires_in = verify_data.get('expires_in', 0)
            if expires_in <= 0:
                logger.error(f"LINE access token expired or invalid expires_in: {expires_in}")
                raise AuthenticationFailed("LINE access token expired")
            
            # Check scope includes profile access
            scope = verify_data.get('scope', '')
            if 'profile' not in scope:
                logger.error(f"Insufficient scope. Required: profile, Got: {scope}")
                raise AuthenticationFailed("Insufficient LINE permissions")
            
            logger.info(f"Token verified successfully. Client ID: {verify_data.get('client_id')}, Expires in: {expires_in}s, Scope: {scope}")
            
            # Step 2: Get user profile (token is verified)
            logger.info("Getting LINE user profile")
            profile_response = requests.get(cls.LINE_PROFILE_API_URL, headers=headers, timeout=10)
            
            if profile_response.status_code != 200:
                logger.error(f"LINE profile API error: {profile_response.status_code} - {profile_response.text}")
                raise AuthenticationFailed("Failed to get LINE user profile")
            
            profile_data = profile_response.json()
            
            # Validate required fields
            if 'userId' not in profile_data or 'displayName' not in profile_data:
                logger.error(f"Invalid LINE profile data: {profile_data}")
                raise AuthenticationFailed("Invalid LINE profile data")
            
            logger.info(f"Successfully verified LINE user: {profile_data['userId']}")
            return profile_data
            
        except requests.Timeout:
            logger.error("LINE API request timeout")
            raise AuthenticationFailed("LINE API request timeout")
        except requests.RequestException as e:
            logger.error(f"LINE API request failed: {str(e)}")
            raise AuthenticationFailed("Failed to verify LINE token")
        except ValueError as e:
            logger.error(f"Invalid JSON response from LINE API: {str(e)}")
            raise AuthenticationFailed("Invalid response from LINE API")
    
    @classmethod
    def get_or_create_user(cls, line_profile):
        """
        Get or create user from LINE profile data
        """
        line_user_id = line_profile['userId']
        display_name = line_profile['displayName']
        
        try:
            # Try to get existing user
            user = User.objects.get(line_user_id=line_user_id)
            
            # Update display name if changed
            if user.display_name != display_name:
                user.display_name = display_name
                user.save(update_fields=['display_name', 'updated_at'])
                
        except User.DoesNotExist:
            # Create new user
            user = User.objects.create(
                line_user_id=line_user_id,
                display_name=display_name,
                registration_source='line',
                username=f"line_{line_user_id}",
                # Set email as optional for LINE users
                email=f"{line_user_id}@line.local"  # Placeholder email
            )
            logger.info(f"Created new LINE user: {user.id}")
        
        return user
    
    @classmethod
    def get_line_user_profile(cls, access_token):
        """
        Get LINE user profile after token verification
        """
        try:
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json'
            }
            
            response = requests.get(cls.LINE_PROFILE_API_URL, headers=headers)
            
            if response.status_code != 200:
                logger.error(f"LINE profile API error: {response.status_code} - {response.text}")
                raise AuthenticationFailed("Failed to get LINE user profile")
            
            return response.json()
            
        except requests.RequestException as e:
            logger.error(f"LINE profile API request failed: {str(e)}")
            raise AuthenticationFailed("Failed to get LINE user profile")
    
    @classmethod
    def authenticate_line_user(cls, access_token):
        """
        Complete LINE authentication flow with JWT
        1. Verify access token
        2. Get user profile
        3. Create or update user
        4. Return user and JWT token pair
        """
        # Step 1: Verify token and get profile
        line_profile = cls.verify_line_token(access_token)
        
        # Step 2: Get or create user
        user = cls.get_or_create_user(line_profile)
        
        # Step 3: Generate JWT token pair
        refresh = RefreshToken.for_user(user)
        
        return user, {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }
