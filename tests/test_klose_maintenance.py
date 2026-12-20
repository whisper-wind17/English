"""Exercise the live pipeline on disposable inputs. Git history is read from the checkout."""
from __future__ import annotations

import csv
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import klose_device_status as devices
import klose_pipeline as pipeline
from klose_current_policy import read_csv, unit_fingerprint
from klose_profile import current_learner, validate_configuration


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="klose-policy-test-")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.base = self.root / "anki/klose"
        pipeline.verification_copy(ROOT, self.root)
        directory = subprocess.check_output(["git", "rev-parse", "--absolute-git-dir"], cwd=ROOT, text=True).strip()
        self.env = dict(os.environ, GIT_DIR=directory, GIT_WORK_TREE=str(self.root),
                        GIT_OPTIONAL_LOCKS="0", PYTHONDONTWRITEBYTECODE="1")
        self.env.setdefault("KLOSE_BASE_COMMIT", "HEAD")

    def check(self, *args, error=None):
        result = subprocess.run([sys.executable, "-B", *args], cwd=self.root, env=self.env,
                                capture_output=True, text=True)
        output = result.stdout + result.stderr
        if error is None:
            self.assertEqual(result.returncode, 0, output)
        else:
            self.assertNotEqual(result.returncode, 0, output)
            self.assertIn(error, output)
        return output

    def verify(self, error=None):
        before = pipeline.data_snapshot(self.root)
        result = self.check("tools/klose_pipeline.py", "verify", error=error)
        self.assertEqual(before, pipeline.data_snapshot(self.root))
        self.assertIn('"release_ready": ' + ("false" if error else "true"), result)

    def test_verify_is_read_only_and_rejects_stale_feedback_and_templates(self):
        self.verify()
        source = self.base / "feedback/learning_support.csv"
        original = source.read_bytes()
        # Synthetic evidence only in the disposable fixture.
        source.write_text("Token,Status,ObservedAt,Evidence\nschool,needs-support,2026-12-20,fixture only\n",
                          encoding="utf-8")
        self.verify(error="future_vocab_review.csv")
        source.write_bytes(original)
        css = self.base / "anki/styling.css"
        css.write_bytes(css.read_bytes() + b"\n/* test only */\n")
        self.verify(error="releases/current.json")
        self.check("tools/klose_pipeline.py", "verify", "--report", str(self.base / "releases/current.json"),
                   error="outside the repository")

    def test_explicit_hold_survives_all_and_resume_restores_release(self):
        before = pipeline.data_snapshot(self.root)
        targets = self.base / "learner/admission_decisions.csv"
        original = targets.read_bytes()
        decisions = read_csv(targets)
        excluded = {r[k] for r in decisions for k in ("NoteID", "PreferredNoteID")}
        released = read_csv(self.base / "publish/study.csv")
        ids = {r["NoteID"]: r for r in read_csv(self.base / "master/note_registry_extensions.csv")}
        active = [r["NoteID"] for r in released if "stage::nce1-current" in r["Tags"].split()
                  and r["NoteID"] in ids and r["NoteID"] not in excluded]
        if not active:
            self.skipTest("No free NCE1 target for isolated hold")
        nid = "KV003286" if "KV003286" in active else active[0]
        profile, level = current_learner(self.base)
        with targets.open("a", encoding="utf-8", newline="") as handle:
            csv.writer(handle, lineterminator="\n").writerow(
                [profile, level, nid, "held", "", unit_fingerprint(ids[nid]), "", "fixture only", "model", "2026-12-20"])
        self.check("tools/klose_pipeline.py", "all")
        actual = read_csv(self.base / "publish/study.csv")
        self.assertEqual([r["NoteID"] for r in released], [r["NoteID"] for r in actual])
        held = next(r for r in actual if r["NoteID"] == nid)
        self.assertEqual(held["LearningOrder"], "")
        self.assertIn("stage::library", held["Tags"].split())
        orders = sorted(r["LearningOrder"] for r in actual if r["LearningOrder"])
        self.assertEqual(orders, [f"{i:06d}" for i in range(1, len(orders) + 1)])
        after = pipeline.data_snapshot(self.root)
        for path in ("master/note_registry_extensions.csv", "master/source_occurrences.csv",
                     "learner/presentation_review_registry.csv", "expressions/publish/anki-import.csv"):
            key = "anki/klose/" + path
            self.assertEqual(before[key], after[key])
        targets.write_bytes(original)
        self.check("tools/check_klose_nce1_complete.py", error="cannot be held")
        self.check("tools/klose_pipeline.py", "all")
        self.assertEqual(before, pipeline.data_snapshot(self.root))

    def test_level_has_a_single_source_and_never_migrates_implicitly(self):
        scope = self.base / "config/curriculum_segments.json"
        original = scope.read_bytes()
        scope.write_text(json.dumps(dict(json.loads(original), LearnerLevel=5)))
        with self.assertRaisesRegex(SystemExit, "cannot redefine"):
            validate_configuration(self.base)
        scope.write_bytes(original)
        p = self.base / "config/profile.json"
        level = int(current_learner(self.base)[1]) + 1
        p.write_text(json.dumps(dict(json.loads(p.read_bytes()), learner_level=level)))
        before = pipeline.data_snapshot(self.root)
        self.check("tools/klose_pipeline.py", "build", error="Profile migration required")
        self.assertEqual(before, pipeline.data_snapshot(self.root))
        self.assertEqual(current_learner(self.base)[1], str(level))

    def test_device_receipts_are_scoped_and_do_not_confirm_another_device(self):
        ledger = json.loads((self.base / "releases/device_receipts.json").read_bytes())
        manifest = json.loads((self.base / "releases/current.json").read_bytes())
        ledger["receipts"] = [r for r in ledger["receipts"] if r["device"] == "desktop"]
        state = devices.compare(ledger, manifest)
        self.assertEqual("pending", state["vocabulary"]["ipad"]["status"])
        unexpected = dict(ledger["receipts"][-1], device="ipad", status=devices.STATES["ipad"])
        with self.assertRaisesRegex(SystemExit, "No matching device confirmation"):
            devices.compare(dict(ledger, receipts=[*ledger["receipts"], unexpected]), manifest)
        manifest["vocabulary"]["sha256"] = "0" * 64
        changed = devices.compare(ledger, manifest)
        self.assertFalse(changed["vocabulary"]["desktop"]["repository_csv_unchanged"])
        self.assertEqual(changed["expressions"], state["expressions"])
        ledger["receipts"][-1]["repository_expected_artifact_sha256"] = "0" * 64
        with self.assertRaisesRegex(SystemExit, "archived manifest"):
            devices.compare(ledger, manifest)

    def test_verification_ignores_local_material_and_persist_rejects_dirty_checkout(self):
        before = pipeline.data_snapshot(self.root)
        paths = ["feedback/raw/observations.csv", "private/notes.txt", "releases/private/device.json",
                 "feedback/screenshots/test.png", "collection.anki2", "backup.colpkg", "__pycache__/state.pyc"]
        for item in paths:
            target = self.base / item
            target.parent.mkdir(exist_ok=True, parents=True)
            target.write_bytes(b"fixture only")
        self.assertEqual(before, pipeline.data_snapshot(self.root))
        with tempfile.TemporaryDirectory() as other:
            pipeline.verification_copy(self.root, Path(other))
            for item in paths:
                self.assertFalse((Path(other) / "anki/klose" / item).exists())
        self.check("tools/klose_pipeline.py", "all", "--persist", error="clean checkout")
