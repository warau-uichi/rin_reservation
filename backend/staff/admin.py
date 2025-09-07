from django.contrib import admin
from .models import Staff, StaffService, TimeSlotSettings, WorkingHours, StaffScheduleException


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'role', 'is_active', 'created_at']
    list_filter = ['role', 'is_active', 'created_at']
    search_fields = ['name', 'email']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(StaffService)
class StaffServiceAdmin(admin.ModelAdmin):
    list_display = ['staff', 'service', 'skill_level', 'is_active', 'created_at']
    list_filter = ['skill_level', 'is_active', 'created_at']
    search_fields = ['staff__name', 'service__name']
    readonly_fields = ['id', 'created_at']


@admin.register(TimeSlotSettings)
class TimeSlotSettingsAdmin(admin.ModelAdmin):
    list_display = ['slot_duration_minutes', 'business_start_time', 'business_end_time', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(WorkingHours)
class WorkingHoursAdmin(admin.ModelAdmin):
    list_display = ['staff', 'day_of_week', 'start_time', 'end_time', 'schedule_type', 'is_active']
    list_filter = ['day_of_week', 'schedule_type', 'is_active']
    search_fields = ['staff__name']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(StaffScheduleException)
class StaffScheduleExceptionAdmin(admin.ModelAdmin):
    list_display = ['staff', 'date', 'start_time', 'end_time', 'exception_type', 'is_active']
    list_filter = ['exception_type', 'is_active', 'date']
    search_fields = ['staff__name', 'notes']
    readonly_fields = ['id', 'created_at', 'updated_at']
