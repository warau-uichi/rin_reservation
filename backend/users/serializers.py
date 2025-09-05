from rest_framework import serializers
from django.contrib.auth import get_user_model
from rest_framework.authtoken.models import Token

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    User serializer for API responses
    """
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'display_name', 'phone', 'line_user_id', 'registration_source',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at', 'line_user_id']


class LineLoginSerializer(serializers.Serializer):
    """
    Serializer for LINE Login authentication
    """
    access_token = serializers.CharField(
        help_text="LINE access token obtained from LINE Login"
    )
    
    def validate_access_token(self, value):
        """
        Validate the LINE access token
        """
        if not value:
            raise serializers.ValidationError("Access token is required")
        return value


class AuthTokenSerializer(serializers.Serializer):
    """
    Serializer for authentication token response
    """
    token = serializers.CharField()
    user = UserSerializer()


class LineUserProfileSerializer(serializers.Serializer):
    """
    Serializer for LINE user profile data
    """
    userId = serializers.CharField()
    displayName = serializers.CharField()
    pictureUrl = serializers.CharField(required=False, allow_blank=True)
    statusMessage = serializers.CharField(required=False, allow_blank=True)