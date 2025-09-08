"""
API URL configuration
"""
from django.urls import path, include
from rest_framework.decorators import api_view
from rest_framework.response import Response

@api_view(['GET'])
def health_check(request):
    """Health check endpoint"""
    return Response({'status': 'ok', 'message': 'Acupuncture Booking API is running'})

urlpatterns = [
    path('health/', health_check, name='health-check'),
    path('auth/', include('users.urls')),
    path('services/', include('services.urls')),
    path('staff/', include('staff.urls')),
    path('bookings/', include('bookings.urls')),
]