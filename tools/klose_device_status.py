"""Read per-deck device evidence without inferring sync, local hashes or learning outcomes."""
from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "anki/klose/releases"
DOMAINS = ("vocabulary", "expressions")
STATES = {"desktop": "user-confirmed-import-and-sync", "ipad": "user-confirmed-sync-and-spot-check"}


# Pre-split, human-written checkpoints. Their release IDs are verified below.
LEGACY = {
    "6bb4c6d0b5c4c7be27549f2303bd588da3fc84e6": ("2026-09-12", DOMAINS),
    "01dcdce7bf33ce9d37232525b236f7d32f72114b": ("2026-11-02", ("vocabulary",)),
}


def historical(commit, path):
    proc = subprocess.run(["git", "show", f"{commit}:{path}"], cwd=ROOT, capture_output=True)
    if proc.returncode:
        raise SystemExit(f"Missing device evidence at {commit}:{path}")
    return proc.stdout.decode("utf-8")


def compare(ledger, current):
    if ledger.get("schema_version") != 2 or not isinstance(ledger.get("receipts"), list):
        raise SystemExit("Unsupported device ledger")
    result = {domain: {device: {"status": "pending"} for device in STATES} for domain in DOMAINS}
    manifests, seen = {}, set()
    for row in ledger["receipts"]:
        name, device, commit = row["domain"], row["device"], row["evidence_commit"]
        if (name not in DOMAINS or device not in STATES or row["status"] != STATES[device]
                or not re.fullmatch(r"[a-f0-9]{40}", commit) or row["evidence_path"] not in {"NEXT.md", "anki/klose/NEXT.md"}):
            raise SystemExit("Invalid device receipt or evidence reference")
        day = date.fromisoformat(row["confirmation_date"])
        if commit not in manifests:
            manifests[commit] = json.loads(historical(commit, "anki/klose/releases/current.json"))
        manifest = manifests[commit]
        evidence = historical(commit, row["evidence_path"])
        if manifest["release_id"] != row["release_id"] or row["release_id"] not in evidence:
            raise SystemExit(f"Unbound release evidence: {name}/{device}")
        key = (commit, name, device)
        if key in seen:
            raise SystemExit("Duplicate device receipt")
        seen.add(key)
        if row["evidence_path"] == "NEXT.md":
            when, domains = LEGACY.get(commit, (None, ()))
            valid = (device == "desktop" and day.isoformat() == when and name in domains
                     and row["device_local_sha256"] is None)
        else:
            marker = f"device-confirmed {day.isoformat()} {name} {device} {row['release_id']}"
            if row["device_local_sha256"] is not None:
                marker += " " + row["device_local_sha256"]
            valid = marker in evidence.splitlines()
        if not valid:
            raise SystemExit(f"No matching device confirmation: {name}/{device}")
        old = manifest[name]
        if old["rows"] != row["rows"] or old["sha256"] != row["repository_expected_artifact_sha256"]:
            raise SystemExit(f"Device receipt does not match archived manifest: {name}/{device}")
        if row["device_local_sha256"] not in (None, old["sha256"]):
            raise SystemExit(f"Local file differs from reported release: {name}/{device}")
        previous = result[name][device]
        if "date" in previous and day.isoformat() < previous["date"]:
            raise SystemExit("Receipts must be in chronological order per deck and device")
        result[name][device] = {
            "date": day.isoformat(), "status": row["status"], "reported_release_id": row["release_id"],
            "repository_csv_unchanged": old["sha256"] == current[name]["sha256"],
            "repository_templates_unchanged": old["template_sha256"] == current[name]["template_sha256"],
            "local_csv_hash_verified": row["device_local_sha256"] is not None,
        }
    if any((commit, name, "desktop") not in seen for commit, (_, domains) in LEGACY.items() for name in domains):
        raise SystemExit("Missing historical device confirmation")
    return result


def main():
    ledger = json.loads((BASE / "device_receipts.json").read_text(encoding="utf-8"))
    current = json.loads((BASE / "current.json").read_text(encoding="utf-8"))
    print(json.dumps(compare(ledger, current), indent=2))


if __name__ == "__main__":
    main()
