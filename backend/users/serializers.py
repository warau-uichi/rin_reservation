from rest_framework import serializers
from django.utils.text import slugify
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


class CustomerCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, style={'input_type': 'password'})

    class Meta:
        model = User
        fields = [
            'id', 'display_name', 'email', 'phone', 'password',
            'registration_source', 'line_user_id'
        ]
        read_only_fields = ['id', 'registration_source']

    def validate(self, attrs):
        email = attrs.get('email')
        phone = attrs.get('phone')
        if not email and not phone:
            raise serializers.ValidationError('Either email or phone is required.')
        if email and User.objects.filter(email=email).exists():
            raise serializers.ValidationError({'email': 'This email is already registered.'})
        if phone and User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError({'phone': 'This phone number is already registered.'})
        return attrs

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        line_user_id = validated_data.get('line_user_id')
        if not line_user_id:
            base_line_id = slugify(validated_data.get('display_name') or 'customer') or 'customer'
            candidate = base_line_id
            counter = 1
            while User.objects.filter(line_user_id=candidate).exists():
                candidate = f"{base_line_id}-{counter}"
                counter += 1
            validated_data['line_user_id'] = candidate

        username_base = (validated_data.get('email') or validated_data.get('phone') or validated_data['line_user_id']).split('@')[0]
        username = username_base
        counter = 1
        while User.objects.filter(username=username).exists():
            username = f"{username_base}{counter}"
            counter += 1

        user = User(
            username=username,
            registration_source=validated_data.get('registration_source', 'phone'),
            display_name=validated_data.get('display_name') or username,
            email=validated_data.get('email'),
            phone=validated_data.get('phone'),
            line_user_id=validated_data['line_user_id']
        )
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user
