"""Guard the single publishing job and the archived intake transactions."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github/workflows"
CANONICAL = WORKFLOWS / "build-klose-vocabulary.yml"


class WorkflowWriters(unittest.TestCase):
    def test_only_main_publish_job_writes(self):
        for path in WORKFLOWS.glob("*.y*ml"):
            with self.subTest(workflow=path.name):
                data = path.read_text(encoding="utf-8")
                self.assertNotRegex(data, r"git\s+(push|pull|rebase)\b|write-all|pull_request_target")
                self.assertRegex(data, r"(?m)^permissions:\n  contents: read$")
                readonly, _, publish = data.partition("\n  persist:\n")
                self.assertNotRegex(readonly, r"contents:\s*write|--persist")
                if path != CANONICAL:
                    self.assertFalse(publish)
                    continue
                self.assertNotIn("    paths:", readonly)
                self.assertIn("needs: [build-valid, release-ready]", publish)
                self.assertIn("github.event_name == 'push' && github.ref == 'refs/heads/main'", publish)
                self.assertEqual(1, len(re.findall(r"contents:\s*write", publish)))
                self.assertEqual(1, publish.count("klose_pipeline.py all --persist"))

    def test_archived_jobs_cannot_reactivate_by_name(self):
        archive = ROOT / "docs/archive/workflows/klose-20261220"
        self.assertTrue((archive / "allocate-grade5-6-klose-vocabulary.yml").exists())
        for retired in archive.glob("*.yml"):
            self.assertFalse((WORKFLOWS / retired.name).exists(), retired.name)
