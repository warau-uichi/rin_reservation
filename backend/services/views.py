from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

from .models import Service
from .serializers import ServiceSerializer, ServiceListSerializer
from staff.models import Staff
from staff.serializers import StaffWithServicesSerializer


class ServiceListCreateView(generics.ListCreateAPIView):
    """
    List all services or create a new service
    """
    queryset = Service.objects.filter(is_active=True)
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ServiceListSerializer
        return ServiceSerializer


class ServiceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a service
    """
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer
    permission_classes = [IsAuthenticated]


@extend_schema(
    parameters=[
        OpenApiParameter(
            name='service_id',
            type=OpenApiTypes.UUID,
            location=OpenApiParameter.QUERY,
            required=True,
            description='Service ID to get available staff for'
        ),
    ],
    responses={200: StaffWithServicesSerializer(many=True)},
    description='Get staff members who can provide the specified service'
)
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_available_staff_for_service(request):
    """
    Get staff members who can provide a specific service
    """
    service_id = request.query_params.get('service_id')
    
    if not service_id:
        return Response(
            {'error': 'service_id parameter is required'}, 
            status=status.HTTP_400_BAD_REQUEST
        )
    
    try:
        service = Service.objects.get(id=service_id, is_active=True)
    except Service.DoesNotExist:
        return Response(
            {'error': 'Service not found'}, 
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get staff who can provide this service
    available_staff = Staff.objects.filter(
        staffservice__service=service,
        staffservice__is_active=True,
        is_active=True
    ).distinct()
    
    serializer = StaffWithServicesSerializer(available_staff, many=True)
    return Response(serializer.data)
