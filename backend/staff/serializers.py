from rest_framework import serializers
from .models import Staff, StaffService, TimeSlotSettings, WorkingHours, StaffScheduleException
from services.serializers import ServiceListSerializer


class StaffSerializer(serializers.ModelSerializer):
    """
    Serializer for Staff model
    """
    class Meta:
        model = Staff
        fields = [
            'id', 'name', 'email', 'role', 'is_active', 
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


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
            'id', 'slot_duration_minutes', 'business_start_time', 
            'business_end_time', 'is_active', 'created_at', 'updated_at'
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