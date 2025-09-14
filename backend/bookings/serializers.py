from rest_framework import serializers
from django.utils import timezone
from datetime import timedelta
from .models import Booking
from users.serializers import UserSerializer
from services.serializers import ServiceListSerializer
from staff.serializers import StaffListSerializer


class BookingSerializer(serializers.ModelSerializer):
    """
    Serializer for Booking model
    """
    user = UserSerializer(read_only=True)
    service = ServiceListSerializer(read_only=True)
    staff = StaffListSerializer(read_only=True)
    created_by = StaffListSerializer(read_only=True)
    
    # Write-only fields for creation
    service_id = serializers.UUIDField(write_only=True)
    staff_id = serializers.UUIDField(write_only=True, required=False, allow_null=True)
    
    # Additional computed fields
    duration_minutes = serializers.ReadOnlyField()
    can_be_cancelled = serializers.SerializerMethodField()
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user', 'service', 'staff', 'service_id', 'staff_id',
            'start_time', 'end_time', 'status', 'booking_source',
            'service_name_at_booking', 'service_price_at_booking', 
            'service_duration_at_booking', 'notes', 'created_by',
            'duration_minutes', 'can_be_cancelled',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'user', 'service', 'staff', 'created_by',
            'service_name_at_booking', 'service_price_at_booking',
            'service_duration_at_booking', 'end_time',
            'created_at', 'updated_at'
        ]
    
    def get_can_be_cancelled(self, obj):
        return obj.can_be_cancelled()


class BookingCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating new bookings
    """
    service_id = serializers.UUIDField()
    staff_id = serializers.UUIDField(required=False, allow_null=True)
    
    class Meta:
        model = Booking
        fields = [
            'service_id', 'staff_id', 'start_time', 'booking_source', 'notes'
        ]
    
    def validate(self, data):
        """
        Validate booking data
        """
        from services.models import Service
        from staff.models import Staff
        from .utils import is_staff_available, get_available_staff_for_service
        
        # Validate service exists and is active
        try:
            service = Service.objects.get(id=data['service_id'], is_active=True)
        except Service.DoesNotExist:
            raise serializers.ValidationError("指定されたサービスが見つかりません。")
        
        start_time = data['start_time']
        end_time = start_time + timedelta(minutes=service.duration)
        
        # Validate staff if specified
        if data.get('staff_id'):
            try:
                staff = Staff.objects.get(id=data['staff_id'], is_active=True)
            except Staff.DoesNotExist:
                raise serializers.ValidationError("指定されたスタッフが見つかりません。")
            
            # Check if staff can provide this service
            if not staff.staffservice_set.filter(service=service, is_active=True).exists():
                raise serializers.ValidationError("指定されたスタッフはこのサービスを提供できません。")
            
            # Check staff availability
            if not is_staff_available(staff, service, start_time, end_time):
                raise serializers.ValidationError("指定された時間にスタッフは利用できません。")
        else:
            # Auto-assign available staff
            available_staff = get_available_staff_for_service(service, start_time, end_time)
            if not available_staff:
                raise serializers.ValidationError("指定された時間に利用可能なスタッフがいません。")
            data['staff_id'] = available_staff[0].id
        
        # Validate booking time is in the future
        if start_time <= timezone.now():
            raise serializers.ValidationError("予約時間は現在時刻より後である必要があります。")
        
        return data

    def create(self, validated_data):
        """
        Map incoming IDs to model relations and create Booking.
        Also relies on Booking.save() to snapshot service name/price/duration
        and auto-calculate end_time.
        """
        from services.models import Service
        from staff.models import Staff

        service_id = validated_data.pop('service_id')
        staff_id = validated_data.pop('staff_id', None)

        service = Service.objects.get(id=service_id, is_active=True)
        staff = None
        if staff_id:
            staff = Staff.objects.get(id=staff_id, is_active=True)

        # Attach relations
        validated_data['service'] = service
        validated_data['staff'] = staff

        # Ensure user is set from context if not supplied via save(user=...)
        if 'user' not in validated_data and 'request' in self.context:
            validated_data['user'] = getattr(self.context['request'], 'user', None)

        booking = Booking.objects.create(**validated_data)
        return booking


class BookingListSerializer(serializers.ModelSerializer):
    """
    Simplified serializer for booking list views
    """
    user_name = serializers.CharField(source='user.display_name', read_only=True)
    service_name = serializers.CharField(source='service_name_at_booking', read_only=True)
    staff_name = serializers.CharField(source='staff.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = Booking
        fields = [
            'id', 'user_name', 'service_name', 'staff_name',
            'start_time', 'end_time', 'status', 'status_display',
            'service_price_at_booking'
        ]


class AvailabilityMatrixSerializer(serializers.Serializer):
    """
    Serializer for availability matrix response
    """
    service = ServiceListSerializer()
    matrix = serializers.DictField()
    slot_duration = serializers.IntegerField()
    
    
class TimeSlotSerializer(serializers.Serializer):
    """
    Serializer for individual time slots
    """
    start_time = serializers.TimeField()
    end_time = serializers.TimeField()
    available = serializers.BooleanField()
    staff = StaffListSerializer(many=True)


class AvailableStaffSerializer(serializers.Serializer):
    """
    Serializer for available staff response
    """
    service = ServiceListSerializer()
    start_time = serializers.DateTimeField()
    end_time = serializers.DateTimeField()
    available_staff = StaffListSerializer(many=True)
