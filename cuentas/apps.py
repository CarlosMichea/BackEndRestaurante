from django.apps import AppConfig


class CuentasConfig(AppConfig):
    """Configuración de la aplicación de autenticación y sesiones."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'cuentas'
    verbose_name = 'Cuentas y Sesiones'
