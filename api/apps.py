from django.apps import AppConfig


class ApiConfig(AppConfig):
    """Configuración de la aplicación API REST del restaurante."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'api'
    verbose_name = 'API REST'
