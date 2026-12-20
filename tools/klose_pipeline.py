#!/usr/bin/env python3
"""Canonical local/cloud pipeline. No approvals, identity allocation or Anki writes."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import tempfile
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROTECT = ["klose_profile.py", "check_klose_persistent_state.py", "check_klose_release_history.py", "check_klose_approval_history.py"]
VOCABULARY = [
    "check_grade5_6_premerge_dedup.py", "check_klose_actual_grade4_identity.py",
    "audit_klose_actual_grade4_reuse.py", "check_third_party_learner_content.py",
    "check_klose_nce1_source.py", "prepare_klose_nce1_reconciliation.py", "klose_nce1_state.py",
    "build_klose_vocabulary.py", "apply_klose_actual_grade4.py",
    "apply_klose_actual_grade4_reuse_facts.py", "apply_klose_grade5_6_current.py",
    "apply_klose_grade5_6_reuse_facts.py", "apply_klose_grade5_6_new_facts.py",
    "check_grade5_6_new_learner_content.py", "build_klose_learning_admission.py",
    "apply_klose_grade5_6_learner.py", "apply_third_party_stable_learner.py", "apply_klose_nce1.py",
    "apply_klose_learner_overrides.py", "apply_klose_actual_grade4_reuse_learner.py",
    "apply_third_party_reviewed_pronunciations.py", "apply_klose_release_extensions.py",
    "apply_klose_current_policy.py", "apply_klose_learner_overrides.py",
    "validate_third_party_pronunciation_materialization.py", "apply_klose_prompt_hints.py",
    "sync_klose_learner_review_registry.py", "check_klose_learner.py",
    "validate_third_party_learner_materialization.py", "check_klose_grade5_6_current_merge.py",
    "check_third_party_release_committed_state.py",
]
EXPRESSIONS = ["klose_expression_review_state.py", "build_klose_expressions.py"]
FINALIZE = ["build_klose_release_manifest.py", "klose_device_status.py"]
RELEASE = ["check_klose_nce1_complete.py", "check_klose_release_ready.py", "check_klose_expressions_release_ready.py", "check_klose_feedback.py"]


def run(names, *, root=ROOT, env=None):
    for name in names:
        result = subprocess.run([sys.executable, str(root / "tools" / name)], cwd=root, env=env, capture_output=True, text=True)
        print(f"{'PASS' if result.returncode == 0 else 'FAIL'} {name}", flush=True)
        if result.returncode:
            print(result.stdout + result.stderr, flush=True)
            raise SystemExit(result.returncode)


LOCAL_ONLY = shutil.ignore_patterns(
    "__pycache__", "*.py[cod]", "private", "screenshots", "*.apkg", "*.colpkg", "*.anki2*",
    "*.sqlite", "*.sqlite3", "*.db", "*.db-*", "*.log", ".env", ".env.*", "Thumbs.db", "Desktop.ini", "~$*",
)


def ignored(directory, names):
    result = LOCAL_ONLY(directory, names)
    if Path(directory).name == "feedback":
        result.add("raw")
    return result


def data_snapshot(root=ROOT):
    hashes = {}
    for folder, dirs, files in os.walk(root / "anki/klose"):
        exclude = ignored(folder, dirs + files)
        dirs[:] = [name for name in dirs if name not in exclude]
        for name in files:
            if name not in exclude:
                path = Path(folder) / name
                hashes[path.relative_to(root).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    return hashes


def differences(left, right):
    return sorted(key for key in left.keys() | right.keys() if left.get(key) != right.get(key))


def verification_copy(root, dest):
    """Rebuild from current inputs, including uncommitted changes, outside the working tree."""
    for relative in ("tools", "anki/klose", "anki/人教版一年级起点/master",
                     "8.新概念英语/新概念英语第一册（新版）.xlsx"):
        source, target = root / relative, dest / relative
        if source.is_dir():
            shutil.copytree(source, target, copy_function=shutil.copyfile,
                            ignore=ignored)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)


def verify_read_only():
    # The historical transaction gate runs git show against the actual object database.
    git_dir = subprocess.check_output(["git", "rev-parse", "--absolute-git-dir"],
                                      cwd=ROOT, text=True).strip()
    original = data_snapshot()
    with tempfile.TemporaryDirectory(prefix="klose-verify-") as directory:
        temp = Path(directory)
        verification_copy(ROOT, temp)
        env = dict(os.environ, GIT_DIR=git_dir, GIT_WORK_TREE=str(temp), GIT_OPTIONAL_LOCKS="0")
        run(VOCABULARY + EXPRESSIONS + RELEASE + FINALIZE,
            root=temp, env=env)
        changed = differences(original, data_snapshot(temp))
        if changed:
            raise SystemExit(f"Release blocked: stale generated files: {changed}. Rebuild with all.")
    if differences(original, data_snapshot()):
        raise SystemExit("Data changed during verification. Retry with stable inputs.")
    print("PASS read-only verification against a fresh build", flush=True)


def persist():
    """Never rebase a generated result onto unvalidated upstream inputs."""
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    remote = subprocess.check_output(["git", "rev-parse", "origin/main"], cwd=ROOT, text=True).strip()
    if head != remote:
        raise SystemExit("Remote main changed after checkout; rebuild from current main before persisting")
    names = sorted(set(subprocess.check_output(["git", "diff", "HEAD", "--name-only"], cwd=ROOT, text=True).splitlines()) |
                   set(subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, text=True).splitlines()))
    fixed = {
        "anki/klose/master/vocabulary_master.csv", "anki/klose/master/source_occurrences.csv", "anki/klose/master/build_stats.csv",
        "anki/klose/learner/current.csv", "anki/klose/learner/learning_admission.csv", "anki/klose/learner/presentation_review_registry.csv",
        "anki/klose/expressions/master/release_registry.csv", "anki/klose/expressions/learner/presentation_review_registry.csv",
        "anki/klose/releases/current.json",
    }
    fixed.update("anki/klose/review/" + path for path in (
        "identity_review.csv", "learner_review.csv", "future_vocab_review.csv",
        "example_support_review.csv", "nce1_reconciliation/identity_candidates.csv",
        "nce1_reconciliation/status.json",
    ))
    prefixes = ("anki/klose/publish/", "anki/klose/expressions/publish/")
    if any(n not in fixed and not n.startswith(prefixes) for n in names):
        raise SystemExit(f"Unexpected generated diff scope: {names}")
    if not names:
        print("No generated changes")
        return
    subprocess.run(["git", "add", "--", *names], cwd=ROOT, check=True)
    subprocess.run(["git", "commit", "-m", "data: materialize validated Klose release"], cwd=ROOT, check=True)
    # Fast-forward only. A concurrent change causes push rejection, never a stale rebase.
    subprocess.run(["git", "push", "origin", "HEAD:main"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["build", "verify", "all"])
    parser.add_argument("--baseline")
    parser.add_argument("--report", type=Path)
    parser.add_argument("--persist", action="store_true")
    args = parser.parse_args()
    if args.persist and args.command != "all":
        parser.error("--persist requires all")
    if args.persist and subprocess.check_output(["git", "status", "--porcelain"], cwd=ROOT):
        parser.error("--persist requires a clean checkout")
    if args.command == "verify" and args.report:
        if args.report.resolve().is_relative_to(ROOT) or (args.report.exists() and args.report.stat().st_nlink > 1):
            parser.error("verify reports must be outside the repository and cannot be hard links")
    if args.baseline:
        os.environ["KLOSE_BASE_COMMIT"] = args.baseline
    os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
    status = {"build_valid": False if args.command in {"build", "all"} else None, "release_ready": False if args.command in {"verify", "all"} else None}
    try:
        run(PROTECT)
        if args.command in {"build", "all"}:
            status["build_valid"] = False
            run(VOCABULARY + EXPRESSIONS)
            status["build_valid"] = True
        if args.command == "verify":
            verify_read_only()
            status["release_ready"] = True
        if args.command == "all":
            run(RELEASE)
            run(FINALIZE)
            before = data_snapshot()
            run(VOCABULARY + EXPRESSIONS + RELEASE + FINALIZE)
            changed = differences(before, data_snapshot())
            if changed:
                raise SystemExit(f"Release blocked: repeated build changed data: {changed}")
            print("PASS deterministic rebuild: byte drift=0", flush=True)
            status["release_ready"] = True
        if args.persist:
            persist()
    finally:
        if args.report:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            args.report.write_text(json.dumps(status, indent=2) + "\n")
        print(json.dumps(status), flush=True)


if __name__ == "__main__":
    main()
