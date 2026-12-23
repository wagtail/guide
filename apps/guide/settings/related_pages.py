"""Isolate the disposable demo from database and provider overrides in local.py."""

from .test import *  # noqa: F403

DEBUG = True
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
WAGTAILADMIN_BASE_URL = "http://127.0.0.1:8000"
WAGTAIL_AI["PROVIDERS"]["embedding"] = {  # noqa: F405
    "provider": "openai",
    "model": "text-embedding-nomic-embed-text-v1.5",
    "api_key": "not-needed",
    "api_base": "http://127.0.0.1:1234/v1",
}
