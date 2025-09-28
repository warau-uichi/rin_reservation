import uuid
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
