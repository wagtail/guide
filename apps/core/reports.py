from django.contrib.contenttypes.models import ContentType
from django.db.models import CharField, Count, OuterRef, Subquery
from django.db.models.functions import Cast, Coalesce
from django.utils.translation import gettext_lazy as _
from wagtail.admin.auth import permission_denied
from wagtail.admin.ui.tables import TitleColumn
from wagtail.admin.views.reports import ReportView
from wagtail.models import Page, ReferenceIndex


class InternalLinksReportView(ReportView):
    page_title = _("Internal links")
    header_icon = "link"
    index_url_name = "internal_links_report"
    index_results_url_name = "internal_links_report_results"
    is_searchable = True
    search_fields = ["title"]
    search_backend_name = None
    default_ordering = ("linking_pages", "title", "pk")
    FORMATS = ()
    columns = [
        TitleColumn("title", label=_("Page"), url_name="wagtailadmin_pages:edit"),
        TitleColumn(
            "linking_pages",
            label=_("Linking pages"),
            url_name="wagtailadmin_pages:usage",
        ),
    ]

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_superuser:
            return permission_denied(request)
        return super().dispatch(request, *args, **kwargs)

    def get_base_queryset(self):
        pages = Page.objects.live().filter(depth__gt=1)
        page_type = ContentType.objects.get_for_model(Page)

        # ReferenceIndex stores object IDs as text.
        source_ids = pages.order_by().values_list(Cast("pk", CharField()), flat=True)
        destination_id = Cast(OuterRef("pk"), CharField())
        counts = (
            ReferenceIndex.objects.filter(
                base_content_type=page_type,
                to_content_type=page_type,
                to_object_id=destination_id,
                object_id__in=source_ids,
            )
            .exclude(object_id=destination_id)
            .order_by()
            .values("to_object_id")
            .annotate(total=Count("object_id", distinct=True))
        )
        return pages.annotate(
            linking_pages=Coalesce(Subquery(counts.values("total")), 0)
        )
