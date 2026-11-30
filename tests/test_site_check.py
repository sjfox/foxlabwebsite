"""Check that unpublished drafts do not hide failures in actual website pages."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHELL = '<!DOCTYPE html>\n<html lang="en"></html>'
HOME = '''<!DOCTYPE html><html><head>
<meta property="og:title" content="Test">
<meta property="og:description" content="Test page">
<meta property="og:image" content="https://example.com/image.jpg">
<meta name="twitter:card" content="summary_large_image">
</head><body>Home</body></html>'''


class SiteCheckTests(unittest.TestCase):
    def check(self, content, draft=False):
        with (tempfile.TemporaryDirectory(dir=ROOT, prefix=".site-check-test-") as source_folder,
              tempfile.TemporaryDirectory() as folder):
            source = Path(source_folder) / "index.qmd"
            source.write_text(f"---\ntitle: Test\ndraft: {str(draft).lower()}\n---\n")
            relative = source.relative_to(ROOT).with_suffix(".html")
            output = Path(folder)
            (output / 'index.html').write_text(HOME)
            page = output / relative
            page.parent.mkdir(parents=True, exist_ok=True)
            page.write_text(content)
            return subprocess.run([sys.executable, str(ROOT / 'scripts/check_site.py'), folder],
                                  capture_output=True, text=True)

    def test_unpublished_draft_shell_is_allowed(self):
        result = self.check(SHELL, draft=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_empty_non_draft_page_still_fails(self):
        result = self.check(SHELL)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('missing sharing metadata', result.stdout)

    def test_rendered_draft_still_needs_metadata(self):
        result = self.check('<html><body>Draft content</body></html>', draft=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('missing sharing metadata', result.stdout)


if __name__ == '__main__':
    unittest.main()
