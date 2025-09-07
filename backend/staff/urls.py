from django.urls import path
from . import views

app_name = 'staff'

urlpatterns = [
    # Staff management
    path('', views.StaffListCreateView.as_view(), name='staff-list-create'),
    path('<uuid:pk>/', views.StaffDetailView.as_view(), name='staff-detail'),
    
    # Staff-Service relationships
    path('services/', views.StaffServiceListCreateView.as_view(), name='staff-service-list-create'),
    path('services/<uuid:pk>/', views.StaffServiceDetailView.as_view(), name='staff-service-detail'),
    
    # Time slot settings
    path('time-slot-settings/', views.TimeSlotSettingsListCreateView.as_view(), name='time-slot-settings-list-create'),
    path('time-slot-settings/<uuid:pk>/', views.TimeSlotSettingsDetailView.as_view(), name='time-slot-settings-detail'),
    
    # Working hours
    path('working-hours/', views.WorkingHoursListCreateView.as_view(), name='working-hours-list-create'),
    path('working-hours/<uuid:pk>/', views.WorkingHoursDetailView.as_view(), name='working-hours-detail'),
    
    # Schedule exceptions
    path('schedule-exceptions/', views.StaffScheduleExceptionListCreateView.as_view(), name='schedule-exceptions-list-create'),
    path('schedule-exceptions/<uuid:pk>/', views.StaffScheduleExceptionDetailView.as_view(), name='schedule-exceptions-detail'),
]