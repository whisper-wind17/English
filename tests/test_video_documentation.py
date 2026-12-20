"""Keep the natural history series brief reachable without local production files."""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
BRIEF = ROOT / "video" / "SERIES.md"


class VideoDocumentationTests(unittest.TestCase):
    def test_series_entry_points(self):
        # Resolve relative paths as GitHub does, not relative to the test process.
        for doc in (ROOT / "NEXT.md", ROOT / "video" / "README.md"):
            with self.subTest(doc=doc.name):
                self.assertIn(BRIEF, set(local_links(doc)))
        self.assertTrue(BRIEF.is_file())

    def test_project_routes_are_reachable(self):
        for area in ("anki/klose", "video"):
            for name in ("AGENTS.md", "NEXT.md"):
                doc = ROOT / area / name
                self.assertIn(doc, set(local_links(ROOT / name)))
                for target in local_links(doc):
                    with self.subTest(doc=doc, target=target):
                        self.assertTrue(target.is_relative_to(ROOT) and target.exists(), "missing route")

    def test_video_links_are_portable(self):
        video = BRIEF.parent
        for doc in (BRIEF, video / "README.md", video / "episodes/EP01-pearl/README.md"):
            for target in local_links(doc):
                with self.subTest(doc=doc.name, target=target.name):
                    self.assertTrue(target.is_relative_to(ROOT), "outside repository")
                    self.assertTrue(target.exists(), "missing relative link")


def local_links(doc):
    for href in re.findall(r"\]\(([^)\s]+)\)", doc.read_text(encoding="utf-8")):
        path = href.partition("#")[0]
        if path and not path.startswith(("https://", "http://", "mailto:")):
            yield (doc.parent / path).resolve()
