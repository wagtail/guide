from wagtail.models import Page, Site


def public_pages_for_request(request):
    """Live public pages in the tree Wagtail routes this request through."""
    site = Site.find_for_request(request)
    if site is None:
        return Page.objects.none()

    root = site.root_page.localized
    return Page.objects.descendant_of(root, inclusive=True).live().public()
