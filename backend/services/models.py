import uuid
from django.db import models


class Service(models.Model):
    """
    Service model representing acupuncture treatments and services
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, verbose_name='サービス名')
    description = models.TextField(verbose_name='説明')
    duration = models.IntegerField(verbose_name='施術時間（分）')  # minutes
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        verbose_name='料金'
    )
    is_active = models.BooleanField(default=True, verbose_name='有効')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    class Meta:
        verbose_name = 'サービス'
        verbose_name_plural = 'サービス'
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.duration}分 - ¥{self.price})"
