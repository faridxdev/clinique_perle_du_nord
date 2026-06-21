from django.apps import AppConfig

class SuiviPatientsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'suivi_patients'

    def ready(self):
        import suivi_patients.signals