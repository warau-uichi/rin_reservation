from rest_framework import generics

from .models import Staff, StaffService, WorkingHours, StaffScheduleException
from salons.models import TimeSlotSettings
from .serializers import (
    StaffSerializer, StaffListSerializer, StaffServiceSerializer,
    TimeSlotSettingsSerializer, WorkingHoursSerializer, StaffScheduleExceptionSerializer
)
from .permissions import IsStaffMember, IsStaffAdmin


class StaffListCreateView(generics.ListCreateAPIView):
    """
    List all staff or create a new staff member
    """
    queryset = Staff.objects.filter(is_active=True).select_related('user')
    serializer_class = StaffSerializer
    permission_classes = [IsStaffAdmin]
    
    def get_serializer_class(self):
        if self.request.method == 'GET':
            return StaffListSerializer
        return StaffSerializer


class StaffDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a staff member
    """
    queryset = Staff.objects.select_related('user').all()
    serializer_class = StaffSerializer
    permission_classes = [IsStaffAdmin]

    def perform_destroy(self, instance):
        instance.is_active = False
        instance.save(update_fields=['is_active'])
        if instance.user:
            instance.user.is_active = False
            instance.user.save(update_fields=['is_active'])


class StaffServiceListCreateView(generics.ListCreateAPIView):
    """
    List staff-service relationships or create new ones
    """
    queryset = StaffService.objects.filter(is_active=True)
    serializer_class = StaffServiceSerializer
    permission_classes = [IsStaffAdmin]


class StaffServiceDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete a staff-service relationship
    """
    queryset = StaffService.objects.all()
    serializer_class = StaffServiceSerializer
    permission_classes = [IsStaffAdmin]


class TimeSlotSettingsListCreateView(generics.ListCreateAPIView):
    """
    List time slot settings or create new ones
    """
    queryset = TimeSlotSettings.objects.all()
    serializer_class = TimeSlotSettingsSerializer
    permission_classes = [IsStaffMember]


class TimeSlotSettingsDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete time slot settings
    """
    queryset = TimeSlotSettings.objects.all()
    serializer_class = TimeSlotSettingsSerializer
    permission_classes = [IsStaffMember]


class WorkingHoursListCreateView(generics.ListCreateAPIView):
    """
    List working hours or create new ones
    """
    queryset = WorkingHours.objects.filter(is_active=True)
    serializer_class = WorkingHoursSerializer
    permission_classes = [IsStaffMember]


class WorkingHoursDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete working hours
    """
    queryset = WorkingHours.objects.all()
    serializer_class = WorkingHoursSerializer
    permission_classes = [IsStaffMember]


class StaffScheduleExceptionListCreateView(generics.ListCreateAPIView):
    """
    List schedule exceptions or create new ones
    """
    queryset = StaffScheduleException.objects.filter(is_active=True)
    serializer_class = StaffScheduleExceptionSerializer
    permission_classes = [IsStaffMember]


class StaffScheduleExceptionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update or delete schedule exceptions
    """
    queryset = StaffScheduleException.objects.all()
    serializer_class = StaffScheduleExceptionSerializer
    permission_classes = [IsStaffMember]
