from django.apps import AppConfig


class StaffConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "staff"
    verbose_name = "スタッフ管理"

    def ready(self):
        # Import signal handlers to keep user accounts in sync with staff roles
        from . import signals  # noqa: F401
