from rest_framework import serializers
from .models import User


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model
    """
    class Meta:
        model = User
        fields = [
            'id', 'line_user_id', 'display_name', 'email', 'phone',
            'registration_source', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class UserListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for user list views
    """
    class Meta:
        model = User
        fields = ['id', 'display_name', 'phone', 'registration_source']


class LineLoginSerializer(serializers.Serializer):
    """
    Serializer for LINE login request
    """
    access_token = serializers.CharField(
        max_length=500,
        help_text="LINE access token obtained from LINE Login"
    )


class JWTTokenSerializer(serializers.Serializer):
    """
    Serializer for JWT token response
    """
    access = serializers.CharField(help_text="JWT access token")
    refresh = serializers.CharField(help_text="JWT refresh token")
    user = UserSerializer(help_text="User information")


class CustomerSearchSerializer(serializers.ModelSerializer):
    """Serializer for customer search results."""
    class Meta:
        model = User
        fields = [
            'id', 'display_name', 'email', 'phone',
            'registration_source', 'created_at'
        ]
