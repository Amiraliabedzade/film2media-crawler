import logging
from urllib.parse import urljoin
from .config import CrawlerConfig
from .http_client import HttpClient
from .parser import collect_post_links_from_html, extract_download_rows

logger = logging.getLogger(__name__)

class ArchiveCrawler:
    def __init__(self, config=None):
        self.config = config or CrawlerConfig()
        self.http = HttpClient(self.config)

    def collect_post_links(self, archive_url, max_pages=None):
        found, page = set(), 1
        while max_pages is None or page <= max_pages:
            page_url = archive_url if page == 1 else urljoin(archive_url.rstrip("/") + "/", f"page/{page}/")
            html = self.http.get_html(page_url)
            if html is None:
                break
            new_links = collect_post_links_from_html(html, page_url, self.config.base_url) - found
            logger.info("Archive page %s: %s new posts", page, len(new_links))
            if not new_links:
                break
            found.update(new_links)
            page += 1
        return found

    def extract_post(self, post_url):
        html = self.http.get_html(post_url)
        return extract_download_rows(html, post_url) if html else []

    def close(self):
        self.http.close()
