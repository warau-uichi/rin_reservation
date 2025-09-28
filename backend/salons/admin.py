from django.contrib import admin
from .models import Salon


@admin.register(Salon)
class SalonAdmin(admin.ModelAdmin):
    list_display = ('name', 'timezone', 'contact_email', 'contact_phone', 'created_at')
    search_fields = ('name', 'contact_email', 'contact_phone')
