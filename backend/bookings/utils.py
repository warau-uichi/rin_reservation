import math
from datetime import datetime, timedelta, time, date
import logging
from django.utils import timezone
from django.conf import settings
import pytz
from django.db.models import Q
from typing import List, Dict, Any

from .models import Booking
from staff.models import Staff, StaffService, WorkingHours, StaffScheduleException
from salons.models import TimeSlotSettings
from services.models import Service

logger = logging.getLogger(__name__)


def generate_time_slots(target_date: date, slot_duration_minutes: int = 30) -> List[Dict[str, Any]]:
    """
    Generate time slots for a specific date
    """
    # Get time slot settings
    time_slot_settings = TimeSlotSettings.objects.filter(is_active=True).first()
    if not time_slot_settings:
        # Use default settings
        business_start = time(9, 0)
        business_end = time(18, 0)
        slot_duration = slot_duration_minutes
    else:
        business_start = time_slot_settings.business_start_time
        business_end = time_slot_settings.business_end_time
        slot_duration = time_slot_settings.slot_duration_minutes
    
    slots = []
    # Make timezone-aware datetime
    tz = pytz.timezone(settings.TIME_ZONE)
    current_time = tz.localize(datetime.combine(target_date, business_start))
    end_time = tz.localize(datetime.combine(target_date, business_end))
    
    while current_time < end_time:
        slot_end = current_time + timedelta(minutes=slot_duration)
        slots.append({
            'start_time': current_time.time(),
            'end_time': slot_end.time(),
            'datetime_start': current_time,
            'datetime_end': slot_end
        })
        current_time = slot_end
    
    return slots


def get_required_time_slots(start_datetime: datetime, service_duration_minutes: int, slot_duration_minutes: int = 30) -> List[Dict[str, datetime]]:
    """
    Calculate required time slots for a service booking
    """
    required_slots = math.ceil(service_duration_minutes / slot_duration_minutes)
    
    slots = []
    current_time = start_datetime
    
    for i in range(required_slots):
        slot_end = current_time + timedelta(minutes=slot_duration_minutes)
        slots.append({
            'start_time': current_time,
            'end_time': slot_end
        })
        current_time = slot_end
    
    return slots


def is_staff_available(staff: Staff, service: Service, start_datetime: datetime, end_datetime: datetime) -> bool:
    """
    Check if staff is available for a service at specified time
    """
    target_date = start_datetime.date()
    start_time = start_datetime.time()
    end_time = end_datetime.time()
    day_of_week = start_datetime.weekday()
    
    # Convert Monday=0 to Sunday=0 format for database
    day_of_week = (day_of_week + 1) % 7
    
    # 1. Check if staff can provide this service
    can_provide_service = StaffService.objects.filter(
        staff=staff,
        service=service,
        is_active=True
    ).exists()
    
    if not can_provide_service:
        return False
    
    # 2. Check for conflicting bookings
    conflicting_bookings = Booking.objects.filter(
        staff=staff,
        start_time__lt=end_datetime,
        end_time__gt=start_datetime,
        status='confirmed'
    ).exists()
    
    if conflicting_bookings:
        return False
    
    # 3. Check working hours
    work_hours = WorkingHours.objects.filter(
        staff=staff,
        day_of_week=day_of_week,
        schedule_type='work',
        is_active=True
    )
    
    is_within_work_hours = any(
        wh.start_time <= start_time and end_time <= wh.end_time
        for wh in work_hours
    )
    
    if not is_within_work_hours:
        return False
    
    # 4. Check for break times
    break_times = WorkingHours.objects.filter(
        staff=staff,
        day_of_week=day_of_week,
        schedule_type='break',
        is_active=True
    )
    
    conflicts_with_break = any(
        not (end_time <= bt.start_time or start_time >= bt.end_time)
        for bt in break_times
    )
    
    if conflicts_with_break:
        return False
    
    # 5. Check schedule exceptions
    exceptions = StaffScheduleException.objects.filter(
        staff=staff,
        date=target_date,
        is_active=True
    )
    
    has_exception_conflict = any(
        exc.exception_type in ['holiday', 'break', 'unavailable'] and
        exc.start_time and exc.end_time and
        not (end_time <= exc.start_time or start_time >= exc.end_time)
        for exc in exceptions
    )
    
    if has_exception_conflict:
        return False
    
    return True


def can_book_service_at_time(staff: Staff, service: Service, start_datetime: datetime) -> bool:
    """
    Check if a service can be booked at specified time (considering multiple time slots)
    """
    required_slots = get_required_time_slots(
        start_datetime, 
        service.duration, 
        30  # 30-minute slots
    )
    
    # Check if all required time slots are available
    for slot in required_slots:
        if not is_staff_available(staff, service, slot['start_time'], slot['end_time']):
            return False
    
    return True


def get_available_staff_for_service(service: Service, start_datetime: datetime, end_datetime: datetime) -> List[Staff]:
    """
    Get list of staff available for a service at specified time
    """
    available_staff = []
    
    # Get staff who can provide this service
    capable_staff = Staff.objects.filter(
        staffservice__service=service,
        staffservice__is_active=True,
        is_active=True
    ).distinct()
    
    for staff in capable_staff:
        if is_staff_available(staff, service, start_datetime, end_datetime):
            available_staff.append(staff)
    
    return available_staff


def get_availability_matrix(service_id: str, start_date: date, end_date: date, staff_id: str = None) -> Dict[str, Any]:
    """
    Generate availability matrix for date x time grid
    """
    logger.info(
        "get_availability_matrix: service_id=%s start=%s end=%s staff_id=%s",
        service_id, start_date, end_date, staff_id
    )
    try:
        service = Service.objects.get(id=service_id, is_active=True)
    except Service.DoesNotExist:
        raise ValueError("Service not found")
    logger.debug("service: id=%s name=%s duration=%s", service.id, service.name, service.duration)
    
    # Get staff list
    if staff_id:
        try:
            staff_list = [Staff.objects.get(id=staff_id, is_active=True)]
        except Staff.DoesNotExist:
            raise ValueError("Staff not found")
    else:
        staff_list = Staff.objects.filter(
            staffservice__service=service,
            staffservice__is_active=True,
            is_active=True
        ).distinct()
    try:
        staff_count = len(staff_list)
    except TypeError:
        staff_count = staff_list.count()
    logger.debug("staff_count=%s filtered=%s", staff_count, bool(staff_id))
    
    # Get time slot settings
    settings = TimeSlotSettings.objects.filter(is_active=True).first()
    slot_duration = settings.slot_duration_minutes if settings else 30
    logger.debug("slot_settings_exists=%s slot_duration=%s", bool(settings), slot_duration)
    
    matrix = {}
    current_date = start_date
    
    while current_date <= end_date:
        # Generate time slots for this date
        time_slots = generate_time_slots(current_date, slot_duration)
        matrix[current_date.isoformat()] = {}
        
        for slot in time_slots:
            # Use the timezone-aware datetime from the slot
            slot_datetime = slot['datetime_start']
            
            # Check if service can be booked at this time
            is_available = False
            available_staff = []
            
            for staff in staff_list:
                if can_book_service_at_time(staff, service, slot_datetime):
                    is_available = True
                    available_staff.append({
                        'id': str(staff.id),
                        'name': staff.name
                    })
            
            matrix[current_date.isoformat()][slot['start_time'].strftime('%H:%M')] = {
                'available': is_available,
                'staff': available_staff,
                'slot_start': slot['start_time'].strftime('%H:%M'),
                'slot_end': slot['end_time'].strftime('%H:%M')
            }
        
        current_date += timedelta(days=1)
    
    return {
        'service': {
            'id': str(service.id),
            'name': service.name,
            'duration': service.duration
        },
        'matrix': matrix,
        'slot_duration': slot_duration
    }


def calculate_required_slots(start_time_str: str, service_duration: int, slot_duration: int = 30) -> List[str]:
    """
    Calculate required time slots for a service booking
    Helper function for frontend
    """
    # Parse start time
    start_hour, start_minute = map(int, start_time_str.split(':'))
    start_minutes = start_hour * 60 + start_minute
    
    # Calculate required slots
    required_slots_count = math.ceil(service_duration / slot_duration)
    
    slots = []
    for i in range(required_slots_count):
        slot_start_minutes = start_minutes + (i * slot_duration)
        slot_hour = slot_start_minutes // 60
        slot_minute = slot_start_minutes % 60
        slots.append(f"{slot_hour:02d}:{slot_minute:02d}")
    
    return slots
