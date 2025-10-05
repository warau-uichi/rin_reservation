from django.db import migrations, models
from datetime import time
import uuid


class Migration(migrations.Migration):

    dependencies = [
        ('salons', '0002_default_salon'),
        ('staff', '0005_remove_timeslotsettings'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.CreateModel(
                    name='TimeSlotSettings',
                    fields=[
                        ('id', models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, serialize=False)),
                        ('slot_duration_minutes', models.IntegerField(default=30, verbose_name='時間枠の単位（分）')),
                        ('business_start_time', models.TimeField(default=time(9, 0), verbose_name='営業開始時間')),
                        ('business_end_time', models.TimeField(default=time(18, 0), verbose_name='営業終了時間')),
                        ('is_active', models.BooleanField(default=True, verbose_name='有効')),
                        ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='作成日時')),
                        ('updated_at', models.DateTimeField(auto_now=True, verbose_name='更新日時')),
                    ],
                    options={
                        'verbose_name': '時間枠設定',
                        'verbose_name_plural': '時間枠設定',
                        'ordering': ['-created_at'],
                        'db_table': 'staff_timeslotsettings',
                    },
                ),
            ],
        ),
    ]
