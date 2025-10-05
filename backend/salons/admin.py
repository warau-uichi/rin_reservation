from django.contrib import admin
from .models import Salon, TimeSlotSettings


@admin.register(Salon)
class SalonAdmin(admin.ModelAdmin):
    list_display = ('name', 'timezone', 'contact_email', 'contact_phone', 'created_at')
    search_fields = ('name', 'contact_email', 'contact_phone')


@admin.register(TimeSlotSettings)
class TimeSlotSettingsAdmin(admin.ModelAdmin):
    list_display = (
        'salon',
        'slot_duration_minutes',
        'business_start_time',
        'business_end_time',
        'effective_from',
        'is_active',
        'created_at',
    )
    list_filter = ('salon', 'is_active', 'effective_from', 'created_at')
    search_fields = ('salon__name',)
    readonly_fields = ('id', 'created_at', 'updated_at')
