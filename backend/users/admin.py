from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth import get_user_model

User = get_user_model()


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """
    Admin configuration for custom User model
    """
    list_display = [
        'username', 'display_name', 'email', 'phone', 
        'registration_source', 'line_user_id', 'is_active', 'created_at'
    ]
    list_filter = [
        'registration_source', 'is_active', 'is_staff', 'is_superuser', 'created_at'
    ]
    search_fields = ['username', 'display_name', 'email', 'phone', 'line_user_id']
    ordering = ['-created_at']
    
    fieldsets = BaseUserAdmin.fieldsets + (
        ('LINE Information', {
            'fields': ('line_user_id', 'display_name', 'phone', 'registration_source')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    readonly_fields = ['created_at', 'updated_at', 'line_user_id']
    
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('Additional Information', {
            'fields': ('display_name', 'phone', 'registration_source', 'line_user_id')
        }),
    )
