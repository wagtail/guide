from contextvars import ContextVar

from django.db import models
from django.utils.translation import gettext_lazy as _
from wagtail.documents.models import AbstractDocument, Document
from wagtail.images.models import AbstractImage, AbstractRendition, Image

first_image_pending = ContextVar("first_image_pending", default=False)


class CustomImage(AbstractImage):
    """Custom Image model"""

    admin_form_fields = Image.admin_form_fields


class CustomRendition(AbstractRendition):
    image = models.ForeignKey(
        CustomImage,
        on_delete=models.CASCADE,
        related_name="renditions",
        verbose_name=_("image"),
    )

    class Meta:
        unique_together = (("image", "filter_spec", "focal_point_key"),)

    def img_tag(self, extra_attributes=None):
        is_first_image = first_image_pending.get()
        if is_first_image:
            first_image_pending.set(False)

        attributes = extra_attributes or {}
        if is_first_image or attributes.get("fetchpriority") == "high":
            attributes = {"loading": "eager", **attributes}
        return super().img_tag(attributes)


class CustomDocument(AbstractDocument):
    """Custom Document model"""

    admin_form_fields = Document.admin_form_fields
