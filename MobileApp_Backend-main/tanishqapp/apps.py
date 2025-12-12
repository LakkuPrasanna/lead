from django.apps import AppConfig


class TanishqappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tanishqapp'

    def ready(self):
        import tanishqapp.signals