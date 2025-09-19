from datetime import datetime, date, timedelta
import logging
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import Booking
from .serializers import (
    BookingSerializer, BookingCreateSerializer, BookingListSerializer,
    AvailabilityMatrixSerializer, AvailableStaffSerializer
)
from .utils import get_availability_matrix as get_availability_matrix_util, get_available_staff_for_service, generate_time_slots
from services.models import Service
from staff.models import Staff

logger = logging.getLogger(__name__)

class BookingListCreateView(generics.ListCreateAPIView):
    """
    List user's bookings or create a new booking
    """
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user).order_by('-start_time')
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return BookingCreateSerializer
        return BookingListSerializer
    
    def perform_create(self, serializer):
        # Set the user to the current authenticated user
        serializer.save(user=self.request.user)

    def create(self, request, *args, **kwargs):
        """Use BookingCreateSerializer for validation but return BookingSerializer in response."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        booking: Booking = serializer.instance  # type: ignore
        output = BookingSerializer(booking)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class BookingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a booking
    """
    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Booking.objects.filter(user=self.request.user)
    
    def update(self, request, *args, **kwargs):
        """Allow changing a booking only until 24 hours before start_time."""
        instance = self.get_object()
        if not instance.can_be_cancelled():
            return Response(
                {"error": "変更期限を過ぎています。予約の変更はできません。"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().update(request, *args, **kwargs)

    def partial_update(self, request, *args, **kwargs):
        """Allow partial updates only until 24 hours before start_time."""
        instance = self.get_object()
        if not instance.can_be_cancelled():
            return Response(
                {"error": "変更期限を過ぎています。予約の変更はできません。"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().partial_update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        """Cancel a booking if within cancellation window; otherwise return 400."""
        instance = self.get_object()
        if not instance.can_be_cancelled():
            return Response(
                {"error": "キャンセル期限を過ぎています。キャンセルできません。"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        # Mark as cancelled instead of hard delete
        instance.status = 'cancelled'
        instance.save(update_fields=['status'])
        return Response(status=status.HTTP_204_NO_CONTENT)


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='service_id',
            type=OpenApiTypes.UUID,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Service ID to check availability for'
        ),
        OpenApiParameter(
            name='start_date',
            type=OpenApiTypes.DATE,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Start date for availability check (YYYY-MM-DD)'
        ),
        OpenApiParameter(
            name='end_date',
            type=OpenApiTypes.DATE,
            location=OpenApiParameter.QUERY,
            required=True,
            description='End date for availability check (YYYY-MM-DD)'
        ),
        OpenApiParameter(
            name='staff_id',
            type=OpenApiTypes.UUID,
            location=OpenApiParameter.QUERY,
            required=False,
            description='Optional staff ID to filter availability'
        ),
    ],
    responses={200: AvailabilityMatrixSerializer},
    description='Get availability matrix in date x time format'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_availability_matrix(request):
    """
    Get availability matrix for service booking in date x time format
    """
    service_id = request.query_params.get('service_id')
    start_date_str = request.query_params.get('start_date')
    end_date_str = request.query_params.get('end_date')
    staff_id = request.query_params.get('staff_id')

    logger.info(
        "availability-matrix request params: service_id=%s start_date=%s end_date=%s staff_id=%s user=%s",
        service_id, start_date_str, end_date_str, staff_id, getattr(request.user, 'id', None)
    )
    
    # Validate required parameters
    if not all([service_id, start_date_str, end_date_str]):
        return Response(
            {'error': 'service_id, start_date, and end_date parameters are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
        logger.debug("parsed dates: start=%s end=%s", start_date, end_date)
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Validate date range
    if start_date > end_date:
        return Response(
            {'error': 'start_date must be before or equal to end_date'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    # Limit date range to prevent excessive queries
    if (end_date - start_date).days > 30:
        return Response(
            {'error': 'Date range cannot exceed 30 days'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        matrix_data = get_availability_matrix_util(service_id, start_date, end_date, staff_id)
        logger.info(
            "availability-matrix response summary: slot_duration=%s dates=%s entries=%s",
            matrix_data.get('slot_duration'),
            list(matrix_data.get('matrix', {}).keys()),
            sum(len(v) for v in matrix_data.get('matrix', {}).values()) if matrix_data.get('matrix') else 0,
        )
        return Response(matrix_data)
    except ValueError as e:
        return Response(
            {'error': str(e)}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    except Exception as e:
        logger.exception(
            "availability-matrix internal error: service_id=%s start=%s end=%s staff_id=%s user=%s",
            service_id, start_date_str, end_date_str, staff_id, getattr(request.user, 'id', None)
        )
        return Response(
            {'error': 'Internal server error'}, 
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='service_id',
            type=OpenApiTypes.UUID,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Service ID'
        ),
        OpenApiParameter(
            name='start_time',
            type=OpenApiTypes.DATETIME,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Start time for booking (ISO format)'
        ),
    ],
    responses={200: AvailableStaffSerializer},
    description='Get available staff for a specific service and time'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_staff(request):
    """
    Get available staff for a specific service and time
    """
    service_id = request.query_params.get('service_id')
    start_time_str = request.query_params.get('start_time')
    
    if not all([service_id, start_time_str]):
        return Response(
            {'error': 'service_id and start_time parameters are required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = Service.objects.get(id=service_id, is_active=True)
        start_time = datetime.fromisoformat(start_time_str.replace('Z', '+00:00'))
        end_time = start_time + timedelta(minutes=service.duration)
    except Service.DoesNotExist:
        return Response(
            {'error': 'Service not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    except ValueError:
        return Response(
            {'error': 'Invalid start_time format. Use ISO format'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    available_staff = get_available_staff_for_service(service, start_time, end_time)
    
    from staff.serializers import StaffListSerializer
    response_data = {
        'service': {
            'id': str(service.id),
            'name': service.name,
            'duration': service.duration,
            'price': service.price
        },
        'start_time': start_time,
        'end_time': end_time,
        'available_staff': StaffListSerializer(available_staff, many=True).data
    }
    
    return Response(response_data)


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='date',
            type=OpenApiTypes.DATE,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Date to get time slots for (YYYY-MM-DD)'
        ),
    ],
    responses={200: 'List of time slots'},
    description='Get available time slots for a specific date'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_time_slots(request):
    """
    Get time slots for a specific date
    """
    date_str = request.query_params.get('date')
    
    if not date_str:
        return Response(
            {'error': 'date parameter is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return Response(
            {'error': 'Invalid date format. Use YYYY-MM-DD'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    time_slots = generate_time_slots(target_date)
    
    # Format response
    formatted_slots = [{
        'start_time': slot['start_time'].strftime('%H:%M'),
        'end_time': slot['end_time'].strftime('%H:%M'),
        'datetime_start': slot['datetime_start'].isoformat(),
        'datetime_end': slot['datetime_end'].isoformat()
    } for slot in time_slots]
    
    return Response({
        'date': date_str,
        'slots': formatted_slots
    })
