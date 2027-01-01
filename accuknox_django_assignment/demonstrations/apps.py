from django.apps import AppConfig


class DemonstrationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "demonstrations"

    def ready(self):
        # Register signal receivers when Django loads the app.
        from . import signals  # noqa: F401
