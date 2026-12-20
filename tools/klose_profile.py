"""Current learner contract. Source grades and sealed batch metadata are historical facts."""
from __future__ import annotations

import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1] / "anki/klose"


def current_learner(base: Path = BASE) -> tuple[str, str]:
    config = json.loads((base / "config/profile.json").read_text(encoding="utf-8"))
    name, level = config.get("learner_profile"), config.get("learner_level")
    if name != "klose" or type(level) is not int or level < 1:
        raise SystemExit("Invalid learner_profile or learner_level in config/profile.json")
    return name, str(level)


def validate_configuration(base: Path = BASE) -> None:
    expected = current_learner(base)
    curriculum = json.loads((base / "config/curriculum_segments.json").read_text(encoding="utf-8"))
    if {"LearnerLevel", "LearnerProfile", "learner_level", "learner_profile"} & curriculum.keys():
        raise SystemExit("Curriculum cannot redefine the learner. Use config/profile.json")
    # Accepted scopes are evidence, never defaults. A new level needs an explicit transition.
    for folder in (base, base / "expressions"):
        path = folder / "learner/grade5_6_learning_scope.json"
        scope = json.loads(path.read_text(encoding="utf-8"))
        if (scope.get("LearnerProfile"), str(scope.get("LearnerLevel"))) != expected:
            raise SystemExit(f"Profile migration required: {path.relative_to(base)} disagrees with config/profile.json")


if __name__ == "__main__":
    validate_configuration()
