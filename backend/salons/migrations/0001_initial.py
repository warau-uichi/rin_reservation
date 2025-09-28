# Generated manually
from django.db import migrations, models
import uuid


class Migration(migrations.Migration):

    initial = True

    dependencies = []

    operations = [
        migrations.CreateModel(
            name='Salon',
            fields=[
                ('id', models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, serialize=False)),
                ('name', models.CharField(max_length=255, verbose_name='サロン名')),
                ('timezone', models.CharField(max_length=64, default='Asia/Tokyo', verbose_name='タイムゾーン')),
                ('contact_email', models.EmailField(blank=True, max_length=254, null=True, verbose_name='連絡用メール')),
                ('contact_phone', models.CharField(blank=True, max_length=30, null=True, verbose_name='連絡用電話番号')),
                ('address', models.TextField(blank=True, null=True, verbose_name='住所')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='作成日時')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='更新日時')),
            ],
            options={
                'verbose_name': 'サロン',
                'verbose_name_plural': 'サロン',
                'ordering': ['name'],
            },
        ),
    ]
