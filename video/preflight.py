"""Offline probe for the Klose video workstation. No credentials or TTS calls."""
from contextlib import contextmanager
import json
from pathlib import Path
import secrets
import subprocess
import sys


ROOT = Path(r"D:\KloseVideo")
VOICE = Path(r"C:\workspace\Klose_Tools\Voice")
BLENDER = ROOT / "Tools/Blender-4.5.17/blender.exe"
PILOT = ROOT / "Projects/Klose_Pearl_Blender/Klose_pearl.blend"


@contextmanager
def scratch(parent):
    """Only remove our own files. Do not retry permission errors on Windows."""
    work = parent / ("klose-probe-" + secrets.token_hex(12))
    work.mkdir()
    try:
        yield work
    finally:
        for name in ("probe.tmp", "readback.tmp", "frame.png", "sample.mp4"):
            (work / name).unlink(missing_ok=True)
        work.rmdir()


def write_probe(parent):
    with scratch(parent) as work:
        src, dst = work / "probe.tmp", work / "readback.tmp"
        payload = secrets.token_bytes(20)
        with src.open("xb") as f:
            f.write(payload)
        src.rename(dst)
        if dst.read_bytes() != payload:
            raise OSError("readback mismatch")


def run(*cmd):
    p = subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True,
                       timeout=120, text=True, encoding="utf-8", errors="replace")
    if p.returncode:
        raise RuntimeError(f"{Path(cmd[0]).name}: {(p.stdout + p.stderr)[-500:]}")
    return p.stdout


def verify_sample(info):
    streams = info["streams"]
    if len(streams) != 2:
        raise ValueError("expected one video and one audio stream")
    v, a = streams
    if (v["codec_name"], v["pix_fmt"], v["r_frame_rate"], int(v["nb_frames"]),
            a["codec_name"]) != ("h264", "yuv420p", "30/1", 15, "aac"):
        raise ValueError("unexpected codec, frame rate or frame count")
    for stream in streams:
        if not (0.5 - 1/30 <= float(stream["duration"]) <= 0.5 + 1/30):
            raise ValueError("unexpected duration")


RENDER = """
import bpy, sys
s = bpy.context.scene
s.frame_set(120)
s.render.resolution_percentage = 20
s.render.image_settings.file_format = 'PNG'
s.render.use_border = False
s.cycles.samples = 1
s.render.threads_mode = 'FIXED'
s.render.threads = 4
s.render.filepath = sys.argv[-1]
bpy.ops.render.render(write_still=True)
"""


def render_probe(projects, output, blender, scene):
    for p in (blender, scene):
        if not p.is_file():
            raise FileNotFoundError(str(p))
    with scratch(projects) as src, scratch(output) as dst:
        png, mp4 = src / "frame.png", dst / "sample.mp4"
        run(blender, "--background", "--factory-startup", "--disable-autoexec",
            scene, "--python-exit-code", "4", "--python-expr", RENDER, "--", png)
        if not png.is_file() or png.stat().st_size == 0:
            raise RuntimeError("Blender did not write a frame")
        run("ffmpeg", "-nostdin", "-v", "error", "-n", "-loop", "1", "-framerate",
            "30", "-i", png, "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
            "-t", "0.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", mp4)
        verify_sample(json.loads(run("ffprobe", "-v", "error", "-show_streams",
                                     "-of", "json", mp4)))
        run("ffmpeg", "-v", "error", "-xerror", "-nostdin", "-i", mp4,
            "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")


def check(label, fn, *args):
    try:
        fn(*args)
    except (OSError, RuntimeError, ValueError, KeyError, subprocess.SubprocessError) as e:
        print(f"FAIL {label}: {e}", flush=True)
        return False
    print(f"PASS {label}", flush=True)
    return True


def main():
    projects, output = ROOT / "Projects", ROOT / "Output"
    ready = [check(str(p), write_probe, p) for p in (projects, output)]
    # The optional handoff check touches only a fresh subdirectory, never narration or takes.
    if not check("Voice staging", write_probe, VOICE):
        print("NOTE: new voice drafts need write access to Voice. Existing audio may be reused.")
    if not all(ready):
        print("STOP: check local project folders. No rendering attempted.")
        return 2
    if not check("Blender + FFmpeg + ffprobe", render_probe, projects, output, BLENDER, PILOT):
        return 1
    print("PASS local video I/O only. No TTS, OpenCL or final-content validation.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
