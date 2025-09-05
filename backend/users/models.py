import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User model for LINE authentication support
    """
    REGISTRATION_SOURCE_CHOICES = [
        ('line', 'LINE'),
        ('phone', '電話'),
        ('walk_in', '来店'),
        ('staff', 'スタッフ登録'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    line_user_id = models.CharField(
        max_length=100, 
        unique=True, 
        null=True, 
        blank=True,
        verbose_name='LINE User ID'
    )
    display_name = models.CharField(
        max_length=100, 
        verbose_name='表示名'
    )
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        null=True,
        verbose_name='電話番号'
    )
    registration_source = models.CharField(
        max_length=20, 
        choices=REGISTRATION_SOURCE_CHOICES, 
        default='line',
        verbose_name='登録元'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    # Override username field to make it optional for LINE users
    username = models.CharField(
        max_length=150,
        unique=True,
        null=True,
        blank=True,
        verbose_name='ユーザー名'
    )
    
    class Meta:
        verbose_name = 'ユーザー'
        verbose_name_plural = 'ユーザー'
        constraints = [
            models.CheckConstraint(
                check=models.Q(line_user_id__isnull=False) | models.Q(phone__isnull=False) | models.Q(is_staff=True),
                name='user_must_have_line_or_phone'
            )
        ]
    
    def save(self, *args, **kwargs):
        # Generate username from line_user_id or phone if not provided
        if not self.username:
            if self.line_user_id:
                self.username = f"line_{self.line_user_id}"
            elif self.phone:
                self.username = f"phone_{self.phone}"
            else:
                self.username = f"user_{self.id}"
        
        # Set display_name from first_name + last_name if not provided
        if not self.display_name:
            if self.first_name or self.last_name:
                self.display_name = f"{self.first_name} {self.last_name}".strip()
            else:
                self.display_name = self.username or str(self.id)
        
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.display_name or self.username or str(self.id)
