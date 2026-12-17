"""A review must inherit the coding method without enabling writes."""
import hashlib
import json
from pathlib import Path

from store_project import PACKAGE, RELEASE


def test_coding_scope_survives_harmonization_and_antigravity_delivery():
    original = (PACKAGE / "inputs/ponytail/skills/ponytail/SKILL.md").read_text(encoding="utf-8")
    scope = "Use on any coding task (writing, fixing, refactoring, reviewing, choosing dependencies)"
    assert scope in " ".join(original.split())
    policy = json.loads((PACKAGE / "delivery.json").read_text(encoding="utf-8"))["always_on"]
    assert scope in policy
    assert "A read-only review stays read-only" in policy
    approved = json.loads((Path(__file__).parents[1] / ".github/context-cases.json").read_text(encoding="utf-8"))
    assert hashlib.sha256(policy.encode()).hexdigest() == approved["policy_sha256"]
    assert (RELEASE / "adapters/antigravity/rules/AGENTS.md").read_text(encoding="utf-8").endswith(policy)
