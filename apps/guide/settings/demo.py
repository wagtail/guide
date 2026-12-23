"""Local-only public content demo. Keep all writes separate from development."""

from .dev import *  # noqa: F403

DEMO_DIR = BASE_DIR / ".cache" / "guide-demo"  # noqa: F405
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DEMO_DIR / "demo.sqlite3",
    }
}
MEDIA_ROOT = DEMO_DIR / "media"
MEDIA_URL = "/media/"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}
CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
WAGTAILFRONTENDCACHE = {
    "default": {"BACKEND": "wagtail.contrib.frontend_cache.backends.dummy.DummyBackend"}
}
WAGTAILADMIN_BASE_URL = "http://127.0.0.1:8016"
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]
