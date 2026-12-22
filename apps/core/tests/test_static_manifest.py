import json
import runpy
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.core.cache import cache
from django.template import Context, Template
from django.test import SimpleTestCase, override_settings
from manifest_loader import utils

from apps.guide.settings import base


@override_settings(
    CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}},
    STORAGES={
        "staticfiles": {
            "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
        }
    },
)
class TestProductionStaticManifest(SimpleTestCase):
    def test_uses_current_assets_with_a_previous_manifest_in_shared_cache(self):
        cache.set("webpack_manifest", {"main.js": "main-previous.js"})
        self.addCleanup(cache.delete, "webpack_manifest")
        with TemporaryDirectory() as directory:
            static_root = Path(directory)
            (static_root / "manifest.json").write_text(
                json.dumps({"main.js": "main-current.js"})
            )
            (static_root / "staticfiles.json").write_text(
                json.dumps(
                    {
                        "version": "1.1",
                        "paths": {"main-current.js": "main-current.collected.js"},
                    }
                )
            )

            with (
                patch.dict(base.env, {"SECRET_KEY": "manifest-test"}),
                patch.multiple(
                    base,
                    MANIFEST_LOADER={**base.MANIFEST_LOADER, "output_dir": static_root},
                    SECURE_CSP=base.SECURE_CSP.copy(),
                ),
            ):
                production = runpy.run_module("apps.guide.settings.production")

            with (
                override_settings(DEBUG=False, STATIC_ROOT=static_root),
                patch.dict(utils.APP_SETTINGS, production["MANIFEST_LOADER"]),
            ):
                url = Template("{% load manifest %}{% manifest 'main.js' %}").render(
                    Context()
                )
        self.assertEqual(url, "/static/main-current.collected.js")
