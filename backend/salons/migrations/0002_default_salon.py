from django.db import migrations


def create_default_salon(apps, schema_editor):
    Salon = apps.get_model('salons', 'Salon')
    if not Salon.objects.exists():
        Salon.objects.create(name='デフォルトサロン')


def remove_default_salon(apps, schema_editor):
    Salon = apps.get_model('salons', 'Salon')
    Salon.objects.filter(name='デフォルトサロン').delete()


class Migration(migrations.Migration):

    dependencies = [
        ('salons', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(create_default_salon, remove_default_salon),
    ]
