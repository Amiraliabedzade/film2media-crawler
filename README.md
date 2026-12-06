# Film2Media Archive Crawler

A Python learning project that parses publicly accessible archive pages, collects movie/series post URLs, extracts direct media URLs exposed in returned HTML, and exports metadata to CSV.

> **Responsible use:** Before using this against a real website, review its Terms of Service and `robots.txt`, obtain permission where required, and respect copyright and access restrictions. This tool does not download media, bypass authentication, defeat DRM, or circumvent paywalls or technical protections. Use it only where collection is permitted. The default request delay is 2 seconds.

## Features
- Movie and series archive pagination
- Post title and publicly exposed media URL extraction
- Quality, filename, season, and episode parsing
- CSV export in UTF-8 with BOM
- HTTP timeouts and retries for transient errors
- Configurable request delay and offline unit tests

## Installation
Python 3.9+ is required.

```bash
git clone https://github.com/Amiraliabedzade/film2media-crawler.git
cd film2media-crawler
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
python main.py --movies --max-pages 3
python main.py --series --max-pages 3
python main.py --all --max-pages 3
```

Use a previously saved post list:
```bash
python main.py --movies --posts-file output/post_urls.txt
```

Change output location and delay:
```bash
python main.py --movies --max-pages 2 --delay 2.5 --out output/movies.csv
```

Generated files are stored under `output/` and excluded from Git.

## Tests
```bash
python -m unittest discover -s tests -v
```
Tests use local HTML and do not contact the target website.

## Structure
```text
film2media-crawler/
├── crawler/
│   ├── config.py
│   ├── http_client.py
│   ├── parser.py
│   ├── crawler.py
│   └── exporter.py
├── tests/
├── samples/
├── main.py
├── requirements.txt
└── README.md
```

## Limitations
Website HTML changes may require parser maintenance. Only URLs ending in supported media extensions are recognized. JavaScript-generated, redirect-only, protected, or obfuscated links may not be detected. A discovered URL is not a guarantee that it is active or downloadable.

## License
Choose a license only after confirming you have the right to publish this code. If unsure, leave the repository without a license for now.
