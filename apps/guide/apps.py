from wagtail.images.apps import WagtailImagesAppConfig


class GuideImagesAppConfig(WagtailImagesAppConfig):
    default_attrs = {"loading": "lazy"}
