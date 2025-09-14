import uuid
from django.db import models
from django.utils import timezone
from datetime import timedelta


class Booking(models.Model):
    """
    Booking model representing customer appointments
    """
    STATUS_CHOICES = [
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
        ('archived', 'Archived'),
    ]
    
    BOOKING_SOURCE_CHOICES = [
        ('line', 'LINEミニアプリ'),
        ('phone', '電話予約'),
        ('walk_in', '来店予約'),
        ('staff', 'スタッフ代理予約'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        'users.User', 
        on_delete=models.CASCADE, 
        related_name='bookings',
        verbose_name='顧客'
    )
    service = models.ForeignKey(
        'services.Service', 
        on_delete=models.CASCADE, 
        related_name='bookings',
        verbose_name='サービス'
    )
    staff = models.ForeignKey(
        'staff.Staff', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='bookings',
        verbose_name='担当スタッフ'
    )
    start_time = models.DateTimeField(verbose_name='開始時間')
    end_time = models.DateTimeField(verbose_name='終了時間')
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='confirmed',
        verbose_name='ステータス'
    )
    booking_source = models.CharField(
        max_length=20, 
        choices=BOOKING_SOURCE_CHOICES, 
        default='line',
        verbose_name='予約元'
    )
    
    # Store service information at booking time to protect against price changes
    service_name_at_booking = models.CharField(
        max_length=100, 
        verbose_name='予約時サービス名'
    )
    service_price_at_booking = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        verbose_name='予約時価格'
    )
    service_duration_at_booking = models.IntegerField(
        verbose_name='予約時施術時間（分）'
    )
    
    notes = models.TextField(blank=True, verbose_name='備考')
    created_by = models.ForeignKey(
        'staff.Staff', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='created_bookings',
        verbose_name='作成者'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    class Meta:
        verbose_name = '予約'
        verbose_name_plural = '予約'
        ordering = ['-start_time']
        indexes = [
            models.Index(fields=['start_time', 'end_time']),
            models.Index(fields=['staff', 'start_time']),
            models.Index(fields=['user', 'start_time']),
            models.Index(fields=['status']),
        ]
    
    def save(self, *args, **kwargs):
        # Store service information at booking time
        # Note: UUID primary keys are assigned before save, so use _state.adding
        if self.service and (
            self._state.adding
            or not self.service_name_at_booking
            or self.service_price_at_booking is None
            or self.service_duration_at_booking is None
        ):
            self.service_name_at_booking = self.service.name
            self.service_price_at_booking = self.service.price
            self.service_duration_at_booking = self.service.duration
            
        # Auto-calculate end_time if not provided
        if self.start_time and not self.end_time:
            duration = (self.service_duration_at_booking 
                       if self.service_duration_at_booking
                       else self.service.duration)
            self.end_time = self.start_time + timedelta(minutes=duration)
            
        super().save(*args, **kwargs)
    
    def __str__(self):
        return f"{self.user.display_name} - {self.service_name_at_booking} ({self.start_time.strftime('%Y-%m-%d %H:%M')})"
    
    @property
    def duration_minutes(self):
        """Calculate actual booking duration in minutes"""
        if self.start_time and self.end_time:
            return int((self.end_time - self.start_time).total_seconds() / 60)
        return self.service_duration_at_booking
    
    def can_be_cancelled(self, hours_before=24):
        """Check if booking can be cancelled (default: 24 hours before)"""
        if self.status != 'confirmed':
            return False
        
        cancellation_deadline = self.start_time - timedelta(hours=hours_before)
        return timezone.now() < cancellation_deadline
