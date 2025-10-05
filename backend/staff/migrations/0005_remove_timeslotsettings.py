from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('staff', '0004_staff_add_salon'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.DeleteModel(name='TimeSlotSettings'),
            ],
        ),
    ]
