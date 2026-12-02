from django.apps import AppConfig


class PortfolioConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'portfolio'
    verbose_name = 'Portfólio'

    def ready(self) -> None:
        from .signals import connect_media_cleanup_signals

        connect_media_cleanup_signals()
