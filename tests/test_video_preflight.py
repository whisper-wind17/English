"""Portable tests. No Windows installation, paid API or production files needed."""
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from video import preflight as probe


def streams():
    return {"streams": [
        {"codec_name": "h264", "pix_fmt": "yuv420p", "r_frame_rate": "30/1",
         "nb_frames": "15", "duration": "0.500"},
        {"codec_name": "aac", "duration": "0.500"},
    ]}


class DefaultLocations(unittest.TestCase):
    def test_voice_is_under_the_video_root(self):
        self.assertEqual(probe.VOICE, probe.ROOT / "Voice")
        self.assertTrue(str(probe.ROOT).startswith("D:"))


class VideoPreflightTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.voice = self.root / "Voice"
        self.projects = self.root / "Projects"
        self.output = self.root / "Output"
        for directory in (self.voice, self.projects, self.output):
            directory.mkdir()
        self.script = self.voice / "narration.json"
        self.script.write_bytes(b"keep")
        self.blender = self.root / "blender.exe"
        self.scene = self.projects / "pilot.blend"
        self.blender.touch()
        self.scene.write_bytes(b"scene")
        self.enterContext(patch.multiple(probe, ROOT=self.root, VOICE=self.voice,
                                         BLENDER=self.blender, PILOT=self.scene))
        self.log = self.enterContext(redirect_stdout(StringIO()))

    def test_access_failure_stops_before_render(self):
        for path in (self.projects, self.output):
            with self.subTest(path=path), patch.object(probe, "run") as run:
                def deny(parent):
                    if parent == path:
                        raise PermissionError("no access")
                with patch.object(probe, "write_probe", side_effect=deny):
                    self.assertEqual(probe.main(), 2)
                run.assert_not_called()

    def test_missing_voice_warns_without_blocking_local_render(self):
        with patch.object(probe, "VOICE", self.root / "missing"), \
                patch.object(probe, "render_probe") as render:
            self.assertEqual(probe.main(), 0)
            self.assertIn("NOTE", self.log.getvalue())
            render.assert_called_once()

    def test_failed_render_cleans_only_temporary_files_and_allows_retry(self):
        def fake_run(*cmd):
            if cmd[0] == self.blender:
                self.assertIn("--disable-autoexec", cmd)
                cmd[-1].write_bytes(b"png")
            elif cmd[0] == "ffprobe":
                return json.dumps(streams())
            elif cmd[0] == "ffmpeg" and "-xerror" not in cmd:
                cmd[-1].write_bytes(b"mp4")
            else:
                self.assertEqual(cmd[0], "ffmpeg")
                self.assertIn("-xerror", cmd)
            return ""

        existing = self.output / "sample.mp4"
        existing.write_bytes(b"original")
        with patch.object(probe, "run", side_effect=RuntimeError("failed")):
            self.assertEqual(probe.main(), 1)
        with patch.object(probe, "run", side_effect=fake_run) as run:
            self.assertEqual(probe.main(), 0)
            self.assertEqual(run.call_count, 4)
        self.assertEqual(list(self.root.rglob("klose-probe-*")), [])
        self.assertEqual(existing.read_bytes(), b"original")
        self.assertEqual(self.script.read_bytes(), b"keep")
        self.assertEqual(self.scene.read_bytes(), b"scene")

    def test_rejects_incomplete_or_mistimed_samples(self):
        for index, field, value in [(0, "nb_frames", "14"), (1, "duration", "0.4"),
                                    (0, "pix_fmt", "yuv444p"), (1, "codec_name", "mp3")]:
            info = streams()
            info["streams"][index][field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                probe.verify_sample(info)
        with self.assertRaises(ValueError):
            probe.verify_sample({"streams": streams()["streams"][:1]})
