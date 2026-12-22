from wagtail.contrib.sitemaps import Sitemap


class GuideSitemap(Sitemap):
    def get_urls(self, page=1, site=None, protocol=None):
        urls = super().get_urls(page=page, site=site, protocol=protocol)
        for url_info in urls:
            if "alternates" in url_info:
                url_info["alternates"] = [
                    alternate
                    for alternate in url_info["alternates"]
                    if alternate["location"] is not None
                ]
        return urls
