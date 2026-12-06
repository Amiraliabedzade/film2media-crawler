from dataclasses import dataclass

BASE_URL = "https://www.f2mc.top"
CSV_FIELDS = ["type", "title", "quality_label", "season", "episode", "filename", "post_url", "download_url", "row_text"]
DOWNLOAD_EXTENSIONS = {".mkv", ".mp4", ".mka", ".avi", ".rar", ".zip", ".srt", ".mp3"}

@dataclass(frozen=True)
class CrawlerConfig:
    base_url: str = BASE_URL
    timeout: int = 25
    retries: int = 3
    delay: float = 2.0
    user_agent: str = "Film2MediaArchiveCrawler/2.0 (educational project)"
