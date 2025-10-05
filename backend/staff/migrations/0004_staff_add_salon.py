from django.db import migrations, models


def set_default_salon(apps, schema_editor):
    Staff = apps.get_model('staff', 'Staff')
    Salon = apps.get_model('salons', 'Salon')
    default_salon = Salon.objects.order_by('created_at').first()
    if default_salon:
        Staff.objects.filter(salon__isnull=True).update(salon=default_salon)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('salons', '0002_default_salon'),
        ('staff', '0003_staff_groups'),
    ]

    operations = [
        migrations.AddField(
            model_name='staff',
            name='salon',
            field=models.ForeignKey(
                to='salons.salon',
                on_delete=models.CASCADE,
                related_name='staff_members',
                verbose_name='サロン',
                null=True,
            ),
        ),
        migrations.RunPython(set_default_salon, noop_reverse),
        migrations.AlterField(
            model_name='staff',
            name='salon',
            field=models.ForeignKey(
                to='salons.salon',
                on_delete=models.CASCADE,
                related_name='staff_members',
                verbose_name='サロン',
            ),
        ),
    ]
