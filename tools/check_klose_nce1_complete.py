"""Check complete source coverage independently of the active New-card queue."""
from __future__ import annotations

import json
from collections import Counter

from check_klose_release_ready import load_and_validate_admission
from klose_current_policy import admission_decisions
from klose_nce1_state import BASE, SOURCE_ID, read, reviewed_state
from klose_profile import current_learner
from klose_release_curriculum import textbook_curriculum


def main():
    certificate = json.loads((BASE / "nce1/full_book.json").read_text(encoding="utf-8"))
    source, decisions, proposed = reviewed_state()
    if len(decisions) != len(source) or certificate["RemainingSourceOccurrences"] != 0:
        raise SystemExit("Whole-book NCE1 coverage incomplete")
    targets = {d["NoteID"] for d in decisions.values()}
    if len(targets) != certificate["UniqueLearningTargets"]:
        raise SystemExit("NCE1 target closure mismatch")

    occurrences = [r for r in read(BASE / "master/source_occurrences.csv") if r["SourceID"] == SOURCE_ID]
    actual = Counter((r["NoteID"], r["SourceWord"], int(r["SourceRow"]) - 1) for r in occurrences)
    expected = Counter((r["NoteID"], r["Entry"], int(r["CurriculumOrder"])) for r in decisions.values())
    if actual != expected or len(occurrences) != len(source):
        raise SystemExit("NCE1 source-to-identity provenance drift")
    if any(r["Grade"] or r["Semester"] for r in occurrences):
        raise SystemExit("NCE1 must not invent a Source Grade")

    master = {r["NoteID"]: r for r in read(BASE / "master/vocabulary_master.csv")}
    learner = {r["NoteID"]: r for r in read(BASE / "learner/current.csv")}
    released = {nid for nid, row in master.items() if row["Released"] == "yes"}
    profile, level = current_learner()
    admission = load_and_validate_admission(profile, level, released)
    policy = admission_decisions()
    held = 0
    for nid in sorted(targets):
        if nid not in released or nid not in learner or nid not in admission:
            raise SystemExit(f"NCE1 target missing from release or admission: {nid}")
        if admission[nid]["Status"] == "held":
            decision = policy.get(nid, {})
            if decision.get("Status") != "held" or admission[nid]["Reason"] != decision["Reason"]:
                raise SystemExit(f"NCE1 hold requires a matching explicit decision: {nid}")
            held += 1
        for field in ("British", "American", "MeaningPrimary"):
            if not master[nid].get(field, "").strip("[] /"):
                raise SystemExit(f"NCE1 target missing content: {nid}:{field}")
        row = learner[nid]
        if (row["LearnerProfile"], row["LearnerLevel"]) != (profile, level) or not (
            row["ExampleSentence"].strip() and row["ExampleTranslation"].strip()
        ):
            raise SystemExit(f"NCE1 learner presentation missing: {nid}")

    # Validate the course before holds, even if an entire segment is on pause.
    ordered, states = textbook_curriculum()
    rank = {"stage::grade4-current": 0, "stage::nce1-current": 1, "stage::grade5-6-current": 2}
    segments = [rank[states[n][0]] for n in ordered]
    if not targets.issubset(states) or set(segments) != set(rank.values()) or segments != sorted(segments):
        raise SystemExit("NCE1 segment ordering invalid")
    print(f"NCE1 complete: occurrences={len(source)} targets={len(targets)} "
          f"source_new_identities={len(proposed)} held={held} allowed={len(targets)-held}")


if __name__ == "__main__":
    main()
