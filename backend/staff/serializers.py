from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import Staff, StaffService, WorkingHours, StaffScheduleException, StaffRole
from salons.models import Salon, TimeSlotSettings
from services.serializers import ServiceListSerializer

User = get_user_model()


def _generate_username(base: str) -> str:
    """Generate a unique username based on base string."""
    candidate = base
    counter = 1
    while User.objects.filter(username=candidate).exists():
        candidate = f"{base}{counter}"
        counter += 1
    return candidate


class StaffSerializer(serializers.ModelSerializer):
    """
    Serializer for Staff model
    """
    user_id = serializers.UUIDField(source='user.id', read_only=True)
    salon = serializers.PrimaryKeyRelatedField(queryset=Salon.objects.all())
    display_name = serializers.CharField(write_only=True, required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, required=False, allow_blank=True, style={'input_type': 'password'})

    class Meta:
        model = Staff
        fields = [
            'id', 'user_id', 'salon', 'name', 'email', 'role', 'is_active',
            'display_name', 'password', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user_id', 'created_at', 'updated_at']

    def validate_role(self, value):
        if value not in {role.value for role in StaffRole}:
            raise serializers.ValidationError('Invalid staff role.')
        return value

    def create(self, validated_data):
        password = validated_data.pop('password', None)
        display_name = validated_data.pop('display_name', '')
        email = validated_data.get('email')
        name = validated_data.get('name')

        if not email:
            raise serializers.ValidationError({'email': 'Email is required.'})

        username_base = email.split('@')[0]
        username = _generate_username(username_base)

        user = User(
            username=username,
            email=email,
            display_name=display_name or name,
            registration_source='staff',
            is_staff=True,
        )
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()

        validated_data['user'] = user
        staff = Staff.objects.create(**validated_data)
        return staff

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        display_name = validated_data.pop('display_name', None)
        email = validated_data.get('email')
        is_active = validated_data.get('is_active', instance.is_active)

        user = instance.user
        if user:
            if email and email != user.email:
                user.email = email
            if display_name:
                user.display_name = display_name
            elif display_name == '':
                user.display_name = instance.name
            user.is_active = is_active
            if password:
                user.set_password(password)
            user.save()

        return super().update(instance, validated_data)


class StaffListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for staff list views
    """
    class Meta:
        model = Staff
        fields = ['id', 'name', 'role', 'is_active']


class StaffServiceSerializer(serializers.ModelSerializer):
    """
    Serializer for StaffService relationship
    """
    service = ServiceListSerializer(read_only=True)
    service_id = serializers.UUIDField(write_only=True)
    
    class Meta:
        model = StaffService
        fields = [
            'id', 'staff', 'service', 'service_id', 'is_active', 
            'skill_level', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class StaffWithServicesSerializer(StaffSerializer):
    """
    Staff serializer including available services
    """
    available_services = serializers.SerializerMethodField()
    
    class Meta(StaffSerializer.Meta):
        fields = StaffSerializer.Meta.fields + ['available_services']
    
    def get_available_services(self, obj):
        staff_services = StaffService.objects.filter(
            staff=obj, 
            is_active=True,
            service__is_active=True
        ).select_related('service')
        
        return [{
            'id': str(ss.service.id),
            'name': ss.service.name,
            'duration': ss.service.duration,
            'price': ss.service.price,
            'skill_level': ss.skill_level
        } for ss in staff_services]


class TimeSlotSettingsSerializer(serializers.ModelSerializer):
    """
    Serializer for TimeSlotSettings model
    """
    class Meta:
        model = TimeSlotSettings
        fields = [
            'id', 'salon', 'slot_duration_minutes', 'business_start_time',
            'business_end_time', 'effective_from', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class WorkingHoursSerializer(serializers.ModelSerializer):
    """
    Serializer for WorkingHours model
    """
    day_of_week_display = serializers.CharField(source='get_day_of_week_display', read_only=True)
    schedule_type_display = serializers.CharField(source='get_schedule_type_display', read_only=True)
    
    class Meta:
        model = WorkingHours
        fields = [
            'id', 'staff', 'day_of_week', 'day_of_week_display',
            'start_time', 'end_time', 'schedule_type', 'schedule_type_display',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class StaffScheduleExceptionSerializer(serializers.ModelSerializer):
    """
    Serializer for StaffScheduleException model
    """
    exception_type_display = serializers.CharField(source='get_exception_type_display', read_only=True)
    
    class Meta:
        model = StaffScheduleException
        fields = [
            'id', 'staff', 'date', 'start_time', 'end_time',
            'exception_type', 'exception_type_display', 'notes',
            'is_active', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
