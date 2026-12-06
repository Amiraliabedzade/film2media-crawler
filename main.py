#!/usr/bin/env python3
import argparse
import logging
from pathlib import Path
from crawler.config import CrawlerConfig
from crawler.crawler import ArchiveCrawler
from crawler.exporter import save_csv

def parse_args():
    parser = argparse.ArgumentParser(description="Collect permitted archive metadata and media URLs.")
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--movies", action="store_true")
    modes.add_argument("--series", action="store_true")
    modes.add_argument("--all", action="store_true")
    parser.add_argument("--max-pages", type=int)
    parser.add_argument("--delay", type=float, default=2.0)
    parser.add_argument("--timeout", type=int, default=25)
    parser.add_argument("--out", default="output/download_links.csv")
    parser.add_argument("--posts-file")
    parser.add_argument("--posts-out", default="output/post_urls.txt")
    parser.add_argument("--log-level", default="INFO", choices=["DEBUG", "INFO", "WARNING", "ERROR"])
    return parser.parse_args()

def main():
    args = parse_args()
    logging.basicConfig(level=getattr(logging, args.log_level),
                        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
    config = CrawlerConfig(delay=max(0.0, args.delay), timeout=max(1, args.timeout))
    crawler = ArchiveCrawler(config)
    try:
        if args.posts_file:
            with open(args.posts_file, encoding="utf-8") as handle:
                post_urls = {line.strip() for line in handle if line.strip()}
        else:
            post_urls = set()
            if args.movies or args.all:
                post_urls.update(crawler.collect_post_links(f"{config.base_url}/movies/", args.max_pages))
            if args.series or args.all:
                post_urls.update(crawler.collect_post_links(f"{config.base_url}/series/", args.max_pages))
        if not post_urls:
            raise SystemExit("No post URLs found. Check the archive or input file.")

        posts_path = Path(args.posts_out)
        posts_path.parent.mkdir(parents=True, exist_ok=True)
        posts_path.write_text("\n".join(sorted(post_urls)) + "\n", encoding="utf-8")

        rows, seen = [], set()
        for number, post_url in enumerate(sorted(post_urls), 1):
            logging.info("[%s/%s] %s", number, len(post_urls), post_url)
            for row in crawler.extract_post(post_url):
                if row["download_url"] not in seen:
                    seen.add(row["download_url"])
                    rows.append(row)
            save_csv(rows, args.out)  # incremental save after each post
        logging.info("Saved %s unique links to %s", len(rows), args.out)
    finally:
        crawler.close()

if __name__ == "__main__":
    main()
