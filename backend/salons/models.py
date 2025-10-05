import uuid
from datetime import time
from django.db import models


class Salon(models.Model):
    """Salon represents a physical clinic location."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255, verbose_name='サロン名')
    timezone = models.CharField(max_length=64, default='Asia/Tokyo', verbose_name='タイムゾーン')
    contact_email = models.EmailField(blank=True, null=True, verbose_name='連絡用メール')
    contact_phone = models.CharField(max_length=30, blank=True, null=True, verbose_name='連絡用電話番号')
    address = models.TextField(blank=True, null=True, verbose_name='住所')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    class Meta:
        verbose_name = 'サロン'
        verbose_name_plural = 'サロン'
        ordering = ['name']

    def __str__(self) -> str:
        return self.name


class TimeSlotSettings(models.Model):
    """Salon-wide time slot configuration."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    salon = models.ForeignKey(
        'salons.Salon',
        on_delete=models.CASCADE,
        related_name='time_slot_settings',
        verbose_name='サロン'
    )
    slot_duration_minutes = models.IntegerField(default=30, verbose_name='時間枠の単位（分）')
    business_start_time = models.TimeField(default=time(9, 0), verbose_name='営業開始時間')
    business_end_time = models.TimeField(default=time(18, 0), verbose_name='営業終了時間')
    effective_from = models.DateField(verbose_name='適用開始日', null=True, blank=True)
    is_active = models.BooleanField(default=True, verbose_name='有効')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')

    class Meta:
        verbose_name = '時間枠設定'
        verbose_name_plural = '時間枠設定'
        ordering = ['-effective_from', '-created_at']
        db_table = 'salon_timeslotsettings'

    def __str__(self) -> str:
        return (
            f"時間枠設定 ({self.slot_duration_minutes}分単位, "
            f"{self.business_start_time}-{self.business_end_time})"
        )
