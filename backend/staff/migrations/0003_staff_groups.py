from django.db import migrations

STAFF_GROUPS = ['staff_admin', 'staff_member']


def create_staff_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    for name in STAFF_GROUPS:
        Group.objects.get_or_create(name=name)


def remove_staff_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=STAFF_GROUPS).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('staff', '0002_staff_user'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]

    operations = [
        migrations.RunPython(create_staff_groups, remove_staff_groups),
    ]
