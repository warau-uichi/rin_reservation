from django.db import migrations, models


ADD_SALON_COLUMN = """
ALTER TABLE salon_timeslotsettings
ADD COLUMN IF NOT EXISTS salon_id uuid;
"""

ADD_EFFECTIVE_FROM_COLUMN = """
ALTER TABLE salon_timeslotsettings
ADD COLUMN IF NOT EXISTS effective_from date;
"""

ADD_FOREIGN_KEY = """
DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'salon_timeslotsettings_salon_id_fkey'
    ) THEN
        ALTER TABLE salon_timeslotsettings
        ADD CONSTRAINT salon_timeslotsettings_salon_id_fkey
        FOREIGN KEY (salon_id) REFERENCES salons_salon(id)
        ON DELETE CASCADE;
    END IF;
END $$;
"""

DROP_FOREIGN_KEY = """
ALTER TABLE salon_timeslotsettings
DROP CONSTRAINT IF EXISTS salon_timeslotsettings_salon_id_fkey;
"""

DROP_SALON_COLUMN = """
ALTER TABLE salon_timeslotsettings
DROP COLUMN IF EXISTS salon_id;
"""

DROP_EFFECTIVE_FROM_COLUMN = """
ALTER TABLE salon_timeslotsettings
DROP COLUMN IF EXISTS effective_from;
"""


def assign_default_salon(apps, schema_editor):
    TimeSlotSettings = apps.get_model('salons', 'TimeSlotSettings')
    Salon = apps.get_model('salons', 'Salon')
    default_salon = Salon.objects.order_by('created_at').first()
    if default_salon:
        TimeSlotSettings.objects.filter(salon__isnull=True).update(salon=default_salon)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('salons', '0004_rename_table'),
    ]

    operations = [
        migrations.RunSQL(ADD_SALON_COLUMN, DROP_SALON_COLUMN),
        migrations.RunSQL(ADD_EFFECTIVE_FROM_COLUMN, DROP_EFFECTIVE_FROM_COLUMN),
        migrations.RunSQL(ADD_FOREIGN_KEY, DROP_FOREIGN_KEY),
        migrations.SeparateDatabaseAndState(
            database_operations=[],
            state_operations=[
                migrations.AddField(
                    model_name='timeslotsettings',
                    name='salon',
                    field=models.ForeignKey(
                        to='salons.salon',
                        on_delete=models.CASCADE,
                        related_name='time_slot_settings',
                        verbose_name='サロン',
                    ),
                ),
                migrations.AddField(
                    model_name='timeslotsettings',
                    name='effective_from',
                    field=models.DateField(blank=True, null=True, verbose_name='適用開始日'),
                ),
                migrations.AlterModelOptions(
                    name='timeslotsettings',
                    options={
                        'verbose_name': '時間枠設定',
                        'verbose_name_plural': '時間枠設定',
                        'ordering': ['-effective_from', '-created_at'],
                    },
                ),
            ],
        ),
        migrations.RunPython(assign_default_salon, noop_reverse),
    ]
