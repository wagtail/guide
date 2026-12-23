from django.conf import settings


def suggestions_enabled():
    provider = settings.WAGTAIL_AI.get("PROVIDERS", {}).get("embedding", {})
    return bool(provider.get("model") and provider.get("api_key"))
