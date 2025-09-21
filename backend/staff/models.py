import uuid
from django.db import models
from datetime import time
from enum import Enum


class StaffRole(Enum):
    ADMIN = 'admin'
    STAFF = 'staff'

    @classmethod
    def choices(cls):
        return [(member.value, member.name.title()) for member in cls]


class StaffGroup(Enum):
    ADMIN = 'staff_admin'
    MEMBER = 'staff_member'

    @classmethod
    def values(cls):
        return [member.value for member in cls]

    @classmethod
    def user_in_staff_groups(cls, user) -> bool:
        return user.groups.filter(name__in=cls.values()).exists()

    @classmethod
    def user_in_group(cls, user, group) -> bool:
        group_name = group.value if isinstance(group, cls) else group
        return user.groups.filter(name=group_name).exists()


class Staff(models.Model):
    """
    Staff model representing acupuncture practitioners
    """
    ROLE_CHOICES = [
        (StaffRole.ADMIN.value, 'Admin'),
        (StaffRole.STAFF.value, 'Staff'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(
        'users.User',
        on_delete=models.CASCADE,
        related_name='staff_profile',
        null=True,
        blank=True,
        verbose_name='ユーザーアカウント'
    )
    name = models.CharField(max_length=100, verbose_name='スタッフ名')
    email = models.EmailField(verbose_name='メールアドレス')
    role = models.CharField(
        max_length=20, 
        choices=ROLE_CHOICES, 
        default='staff',
        verbose_name='役割'
    )
    is_active = models.BooleanField(default=True, verbose_name='有効')
    services = models.ManyToManyField(
        'services.Service', 
        through='StaffService', 
        related_name='staff_members',
        verbose_name='対応可能サービス'
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    class Meta:
        verbose_name = 'スタッフ'
        verbose_name_plural = 'スタッフ'
        ordering = ['name']
    
    def __str__(self):
        return self.name


class StaffService(models.Model):
    """
    Staff-Service relationship model with skill level
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff = models.ForeignKey(Staff, on_delete=models.CASCADE, verbose_name='スタッフ')
    service = models.ForeignKey(
        'services.Service', 
        on_delete=models.CASCADE, 
        verbose_name='サービス'
    )
    is_active = models.BooleanField(default=True, verbose_name='有効')
    skill_level = models.IntegerField(
        default=1, 
        choices=[(i, i) for i in range(1, 6)],
        verbose_name='スキルレベル'
    )  # 1-5 skill level
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    
    class Meta:
        verbose_name = 'スタッフサービス'
        verbose_name_plural = 'スタッフサービス'
        unique_together = ['staff', 'service']
        ordering = ['staff__name', 'service__name']
    
    def __str__(self):
        return f"{self.staff.name} - {self.service.name} (Level {self.skill_level})"


class TimeSlotSettings(models.Model):
    """
    Time slot configuration for booking system (30-minute intervals)
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    slot_duration_minutes = models.IntegerField(
        default=30, 
        verbose_name='時間枠の単位（分）'
    )
    business_start_time = models.TimeField(
        default=time(9, 0), 
        verbose_name='営業開始時間'
    )
    business_end_time = models.TimeField(
        default=time(18, 0), 
        verbose_name='営業終了時間'
    )
    is_active = models.BooleanField(default=True, verbose_name='有効')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    class Meta:
        verbose_name = '時間枠設定'
        verbose_name_plural = '時間枠設定'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"時間枠設定 ({self.slot_duration_minutes}分単位, {self.business_start_time}-{self.business_end_time})"


class WorkingHours(models.Model):
    """
    Staff working hours configuration
    """
    SCHEDULE_TYPE_CHOICES = [
        ('work', '勤務時間'),
        ('break', '休憩時間'),
        ('unavailable', '不在時間'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff = models.ForeignKey(
        Staff, 
        on_delete=models.CASCADE, 
        related_name='working_hours',
        null=True, 
        blank=True,
        verbose_name='スタッフ'
    )
    day_of_week = models.IntegerField(
        choices=[(i, ['日', '月', '火', '水', '木', '金', '土'][i]) for i in range(7)],
        verbose_name='曜日'
    )  # 0-6 (Sunday-Saturday)
    start_time = models.TimeField(verbose_name='開始時間')
    end_time = models.TimeField(verbose_name='終了時間')
    schedule_type = models.CharField(
        max_length=20, 
        choices=SCHEDULE_TYPE_CHOICES, 
        default='work',
        verbose_name='スケジュール種別'
    )
    is_active = models.BooleanField(default=True, verbose_name='有効')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    class Meta:
        verbose_name = '勤務時間'
        verbose_name_plural = '勤務時間'
        ordering = ['day_of_week', 'start_time']
    
    def __str__(self):
        staff_name = self.staff.name if self.staff else "全体"
        day_name = ['日', '月', '火', '水', '木', '金', '土'][self.day_of_week]
        return f"{staff_name} - {day_name}曜日 {self.start_time}-{self.end_time} ({self.get_schedule_type_display()})"


class StaffScheduleException(models.Model):
    """
    Staff schedule exceptions for specific dates (holidays, breaks, etc.)
    """
    EXCEPTION_TYPE_CHOICES = [
        ('holiday', '休暇'),
        ('break', '臨時休憩'),
        ('unavailable', '不在'),
        ('extended_hours', '延長勤務'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    staff = models.ForeignKey(
        Staff, 
        on_delete=models.CASCADE, 
        related_name='schedule_exceptions',
        verbose_name='スタッフ'
    )
    date = models.DateField(verbose_name='日付')
    start_time = models.TimeField(null=True, blank=True, verbose_name='開始時間')
    end_time = models.TimeField(null=True, blank=True, verbose_name='終了時間')
    exception_type = models.CharField(
        max_length=20, 
        choices=EXCEPTION_TYPE_CHOICES,
        verbose_name='例外種別'
    )
    notes = models.TextField(blank=True, verbose_name='備考')
    is_active = models.BooleanField(default=True, verbose_name='有効')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='作成日時')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新日時')
    
    class Meta:
        verbose_name = 'スケジュール例外'
        verbose_name_plural = 'スケジュール例外'
        unique_together = ['staff', 'date', 'start_time', 'end_time']
        ordering = ['date', 'start_time']
    
    def __str__(self):
        return f"{self.staff.name} - {self.date} ({self.get_exception_type_display()})"
