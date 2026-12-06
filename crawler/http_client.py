import logging
import time
from urllib.parse import urlparse
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logger = logging.getLogger(__name__)

class HttpClient:
    def __init__(self, config):
        self.config = config
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": config.user_agent,
            "Accept-Language": "fa-IR,fa;q=0.9,en;q=0.8",
        })
        retry = Retry(
            total=config.retries, connect=config.retries, read=config.retries,
            backoff_factor=1, status_forcelist=(429, 500, 502, 503, 504),
            allowed_methods=frozenset({"GET"}),
            respect_retry_after_header=True,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        self.last_request = 0.0

    def get_html(self, url):
        if urlparse(url).scheme not in {"http", "https"}:
            logger.warning("Unsupported URL scheme: %s", url)
            return None
        wait = self.config.delay - (time.monotonic() - self.last_request)
        if wait > 0:
            time.sleep(wait)
        try:
            response = self.session.get(url, timeout=self.config.timeout)
            self.last_request = time.monotonic()
            if response.status_code in (404, 410):
                return None
            response.raise_for_status()
            response.encoding = response.apparent_encoding
            return response.text
        except requests.RequestException as exc:
            logger.warning("Request failed for %s: %s", url, exc)
            return None

    def close(self):
        self.session.close()
