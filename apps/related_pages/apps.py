from django.apps import AppConfig


class RelatedPagesConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.related_pages"
    verbose_name = "Related pages"

    def ready(self):
        # Register the suggestion agent and its page index once models are loaded.
        from . import agents, vector_indexes  # noqa: F401
