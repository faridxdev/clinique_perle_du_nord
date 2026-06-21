from django.apps import AppConfig


class SuiviPatientsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'suivi_patients'
    def ready(self):
        # import signals to ensure they are registered
        try:
            import suivi_patients.signals  # noqa: F401
        except Exception:
            pass
