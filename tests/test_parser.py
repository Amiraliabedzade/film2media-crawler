import unittest
from crawler.parser import collect_post_links_from_html, extract_download_rows, extract_episode_from_url, extract_quality_from_url

BASE = "https://www.f2mc.top"

class ParserTests(unittest.TestCase):
    def test_post_filter(self):
        html = '<a href="/123/movie/">Movie</a><a href="/series/show/">Series</a><a href="/genres/action/">Genre</a><a href="https://elsewhere.test/99/x/">External</a>'
        self.assertEqual(collect_post_links_from_html(html, BASE + "/movies/", BASE),
                         {BASE + "/123/movie/", BASE + "/series/show/"})

    def test_quality_and_episode(self):
        url = "https://cdn.example/show.S02E07.1080p.WEB-DL.mkv"
        self.assertEqual(extract_quality_from_url(url), "1080p")
        self.assertEqual(extract_episode_from_url(url), ("02", "07"))

    def test_download_anchor(self):
        html = '<h1>Sample Movie</h1><a href="https://cdn.example/sample.720p.mp4">720p download</a>'
        rows = extract_download_rows(html, BASE + "/123/sample/")
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["title"], "Sample Movie")
        self.assertEqual(rows[0]["quality_label"], "720p")
        self.assertEqual(rows[0]["filename"], "sample.720p.mp4")

if __name__ == "__main__":
    unittest.main()
