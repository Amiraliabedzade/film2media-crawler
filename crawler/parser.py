import re
from urllib.parse import unquote, urljoin, urlparse, urldefrag
from bs4 import BeautifulSoup
from .config import DOWNLOAD_EXTENSIONS

QUALITY_PATTERN = re.compile(r"(2160p|1440p|1080p|720p|480p|360p|4k|hdtv|web-?dl|bluray|brrip|hdrip|x26[45])", re.I)
EPISODE_PATTERN = re.compile(r"[sS](\d{1,2})[eE](\d{1,3})")

def is_post_url(url, base_url):
    parsed, base = urlparse(url), urlparse(base_url)
    if parsed.netloc.lower() != base.netloc.lower():
        return False
    parts = [part for part in parsed.path.split("/") if part]
    return (len(parts) == 2 and parts[0].isdigit()) or (len(parts) == 2 and parts[0].lower() == "series")

def collect_post_links_from_html(html, page_url, base_url):
    soup = BeautifulSoup(html, "html.parser")
    result = set()
    for anchor in soup.find_all("a", href=True):
        candidate = urldefrag(urljoin(page_url, anchor["href"])).url
        if is_post_url(candidate, base_url):
            result.add(candidate)
    return result

def is_download_url(url):
    path = unquote(urlparse(url).path).lower()
    return any(path.endswith(ext) for ext in DOWNLOAD_EXTENSIONS)

def extract_quality_from_url(url):
    match = QUALITY_PATTERN.search(unquote(urlparse(url).path))
    return match.group(1) if match else ""

def extract_episode_from_url(url):
    match = EPISODE_PATTERN.search(unquote(urlparse(url).path))
    return (match.group(1), match.group(2)) if match else ("", "")

def _make_row(kind, title, post_url, url, row_text):
    season, episode = extract_episode_from_url(url) if kind == "series" else ("", "")
    return {
        "type": kind, "title": title, "post_url": post_url,
        "quality_label": extract_quality_from_url(url), "row_text": row_text[:400],
        "season": season, "episode": episode,
        "filename": unquote(urlparse(url).path.rsplit("/", 1)[-1]),
        "download_url": url,
    }

def extract_download_rows(html, post_url):
    soup = BeautifulSoup(html, "html.parser")
    heading = soup.find("h1")
    title = heading.get_text(" ", strip=True) if heading else ""
    kind = "series" if "/series/" in urlparse(post_url).path else "movie"
    rows, seen = [], set()

    for anchor in soup.find_all("a", href=True):
        url = urldefrag(urljoin(post_url, anchor["href"])).url
        if not is_download_url(url) or url in seen:
            continue
        seen.add(url)
        parent, label = anchor, ""
        for _ in range(3):
            if parent is None:
                break
            label = parent.get_text(" ", strip=True) or label
            parent = parent.parent
        rows.append(_make_row(kind, title, post_url, url, label))

    if not rows:
        pattern = re.compile(r"https?://[^\s\"'<>]+?\.(?:mkv|mp4|mka|avi|rar|zip|srt|mp3)(?:\?[^\s\"'<>]*)?", re.I)
        for match in pattern.finditer(str(soup)):
            url = urldefrag(match.group(0)).url
            if url not in seen:
                seen.add(url)
                rows.append(_make_row(kind, title, post_url, url, ""))
    return rows
