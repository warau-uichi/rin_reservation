from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = [
        'user', 'service_name_at_booking', 'staff', 'start_time', 
        'end_time', 'status', 'booking_source', 'created_at'
    ]
    list_filter = ['status', 'booking_source', 'start_time', 'created_at']
    search_fields = ['user__display_name', 'service_name_at_booking', 'staff__name', 'notes']
    readonly_fields = [
        'id', 'service_name_at_booking', 'service_price_at_booking', 
        'service_duration_at_booking', 'end_time', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'start_time'
