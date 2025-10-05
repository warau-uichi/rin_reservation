from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('salons', '0003_timeslotsettings'),
    ]

    operations = [
        migrations.AlterModelTable(
            name='timeslotsettings',
            table='salon_timeslotsettings',
        ),
    ]
