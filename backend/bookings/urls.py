from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
    # Booking management
    path('', views.BookingListCreateView.as_view(), name='booking-list-create'),
    path('<uuid:pk>/', views.BookingDetailView.as_view(), name='booking-detail'),
    
    # Availability and scheduling
    path('availability-matrix/', views.get_availability_matrix, name='availability-matrix'),
    path('available-staff/', views.get_available_staff, name='available-staff'),
    path('time-slots/', views.get_time_slots, name='time-slots'),
]