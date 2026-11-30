"""Behavior checks for the JSON-to-timeline publishing step."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("build_news", Path(__file__).resolve().parents[1] / "scripts/build_news.py")
news = importlib.util.module_from_spec(spec)
spec.loader.exec_module(news)


class NewsTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.original_root = news.ROOT
        news.ROOT = Path(self.temp.name)
        (news.ROOT / "data").mkdir()
        (news.ROOT / "news").mkdir()

    def tearDown(self):
        news.ROOT = self.original_root
        self.temp.cleanup()

    def render(self, items, include_drafts=False):
        (news.ROOT / "data/news.json").write_text(json.dumps(items))
        news.build(include_drafts=include_drafts)
        return (news.ROOT / "news/_timeline.qmd").read_text()

    def entry(self, title, date="2025-01"):
        return dict(date=date, title=title, summary="A summary", details="Details", tags=["research"])

    def drafts(self, items):
        (news.ROOT / "_drafts").mkdir(exist_ok=True)
        (news.ROOT / "_drafts/news.json").write_text(json.dumps(items))

    def test_publication_never_reads_private_news_drafts(self):
        self.drafts([{"title": "Private unfinished note"}])
        output = self.render([self.entry("Finished update")])
        self.assertIn('id="finished-update"', output)
        self.assertNotIn("Private unfinished note", output)
        self.assertNotIn('value="draft"', output)

    def test_review_shows_undated_drafts_before_finished_news(self):
        draft = self.entry("A draft", "")
        self.drafts([draft])
        output = self.render([self.entry("Finished update")], include_drafts=True)
        self.assertLess(output.index('id="a-draft"'), output.index('id="finished-update"'))
        self.assertIn("Date to add", output)
        self.assertIn('value="draft"', output)
        self.assertIn("1 unfinished update.", output)
        self.assertNotIn('datetime=""', output)

    def test_publication_requires_a_date_and_rejects_draft_entries(self):
        with self.assertRaises(ValueError):
            self.render([self.entry("Missing date", "")])
        entry = self.entry("Still a draft")
        entry["draft"] = True
        with self.assertRaisesRegex(ValueError, "_drafts/news.json"):
            self.render([entry])

    def test_draft_blog_links_work_in_review_but_cannot_be_published(self):
        blog = news.ROOT / "blog/companion"
        blog.mkdir(parents=True)
        (blog / "index.qmd").write_text("---\ntitle: Blog\ndraft: true\n---\n")
        draft = self.entry("Submission", "")
        draft["links"] = [{"label": "Blog draft", "href": "../blog/companion/"}]
        self.drafts([draft])
        output = self.render([self.entry("Finished update")], include_drafts=True)
        self.assertIn('href="../blog/companion/"', output)
        draft["date"] = "2026-01-01"
        with self.assertRaisesRegex(ValueError, "linked blog draft"):
            self.render([draft])

    def test_local_links_cannot_execute_scripts_or_escape_the_project(self):
        entry = self.entry("Unsafe link")
        for href in ["javascript:alert(1)", "//example.com", "../../outside.html"]:
            entry["links"] = [{"label": "Unsafe", "href": href}]
            with self.assertRaises(ValueError):
                self.render([entry])

    def test_new_json_entries_and_tags_appear_in_sorted_output(self):
        old = self.entry("An older update")
        newer = self.entry("Brynn's update", "2026-01-02")
        newer["tags"] = ["new-topic"]
        output = self.render([old, newer])
        self.assertLess(output.index('id="brynns-update"'), output.index('id="an-older-update"'))
        self.assertIn('<option value="new-topic">', output)
        self.assertIn('aria-controls="detail-brynns-update"', output)
        self.assertIn('aria-expanded="true"', output)  # All content is open without JS.

    def test_content_is_text_not_executable_markup(self):
        entry = self.entry("Untrusted <script>")
        entry["details"] = '<img src=x onerror="alert(1)">'
        output = self.render([entry])
        self.assertIn('&lt;img src=x onerror=&quot;', output)
        self.assertNotIn('<img src=x', output)

    def test_duplicate_anchors_and_missing_images_fail_build(self):
        with self.assertRaises(ValueError):
            self.render([self.entry("An update"), self.entry("An update")])
        entry = self.entry("An update")
        entry["images"] = ["../missing.jpg"]
        with self.assertRaises(ValueError):
            self.render([entry])


if __name__ == "__main__":
    unittest.main()
