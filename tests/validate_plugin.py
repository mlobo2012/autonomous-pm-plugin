"""Deterministic plugin surface validator for Phase B.

This file is intentionally stdlib-only. The pytest-capable interpreter on the
target machine does not have PyYAML installed, so frontmatter parsing is kept
small and explicit.
"""

from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]

AGENTS = [
    "evidence-librarian",
    "prioritization-analyst",
    "evidence-adversary",
    "signal-ingestor",
    "drift-sentinel",
    "synthesis-editor",
    "spec-author",
    "assumption-mapper",
    "premortem-red-team",
    "discovery-runner",
    "launch-tracker",
    "adoption-auditor",
    "outcome-adjudicator",
    "victory-bias-auditor",
    "alignment-broadcaster",
    "escalation-router",
    "consensus-checker",
]

REQUIRED_AGENT_H2 = [
    "## Mandate",
    "## Input payload",
    "## Output payload",
    "## Systems & ops",
    "## Hand-off",
]

ADVERSARIES = {
    "evidence-adversary": ("lib/evidence", "verify_citations"),
    "premortem-red-team": ("kill_case",),
    "victory-bias-auditor": ("lib/launch", "adjudicate"),
    "consensus-checker": ("lib/escalation", "classify"),
}

SKILL_REFS = {
    "skills/evidence-store/SKILL.md": [
        "lib/evidence.py",
        "hooks/evidence-gate.sh",
    ],
    "skills/evidence-gated-prioritization/SKILL.md": [
        "lib/evidence.py",
        "hooks/evidence-gate.sh",
    ],
    "skills/signal-drift-sentinel/SKILL.md": [
        "lib/drift.py",
    ],
    "skills/premortem-ship-gate/SKILL.md": [
        "hooks/evidence-gate.sh",
        "lib/escalation.py",
    ],
    "skills/closed-loop-launch/SKILL.md": [
        "lib/launch.py",
    ],
    "skills/alignment-escalation/SKILL.md": [
        "lib/escalation.py",
        "hooks/human-escalation.sh",
    ],
}

COMMANDS = [
    "commands/pm-prioritize.md",
    "commands/pm-drift-scan.md",
    "commands/pm-ship-gate.md",
    "commands/pm-launch-loop.md",
    "commands/pm-standup.md",
    "commands/pm-cycle.md",
]

EXISTING_SKILLS = [
    "competitive-brief",
    "metrics-review",
    "product-brainstorming",
    "roadmap-update",
    "sprint-planning",
    "stakeholder-update",
    "synthesize-research",
    "write-spec",
]


def _strip_quotes(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def split_frontmatter(path):
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing leading --- frontmatter fence")

    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            frontmatter = "\n".join(lines[1:idx])
            body = "\n".join(lines[idx + 1 :])
            return frontmatter, body

    raise ValueError("missing closing --- frontmatter fence")


def parse_frontmatter(path):
    raw, body = split_frontmatter(path)
    parsed = {}
    current_key = None

    for line_no, raw_line in enumerate(raw.splitlines(), start=2):
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("- "):
            if current_key is None:
                raise ValueError("list item without list key on line %d" % line_no)
            if not isinstance(parsed[current_key], list):
                raise ValueError("list item under scalar key on line %d" % line_no)
            parsed[current_key].append(_strip_quotes(stripped[2:]))
            continue

        if raw_line.startswith(" "):
            raise ValueError("unsupported nested frontmatter on line %d" % line_no)

        if ":" not in line:
            raise ValueError("frontmatter line lacks ':' on line %d" % line_no)
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        if not key:
            raise ValueError("empty key on line %d" % line_no)
        if key in parsed:
            raise ValueError("duplicate key %r on line %d" % (key, line_no))

        if value:
            parsed[key] = _strip_quotes(value)
            current_key = None
        else:
            parsed[key] = []
            current_key = key

    return parsed, body


def section_text(body, heading):
    pattern = re.compile(r"^%s\s*$" % re.escape(heading), re.MULTILINE)
    match = pattern.search(body)
    if not match:
        return ""

    next_heading = re.compile(r"^## ", re.MULTILINE).search(body, match.end())
    end = next_heading.start() if next_heading else len(body)
    return body[match.end() : end]


def required_headings_in_order(body):
    position = -1
    for heading in REQUIRED_AGENT_H2:
        next_position = body.find(heading)
        if next_position == -1 or next_position <= position:
            return False
        position = next_position
    return True


def check_agent_files_exist():
    missing = [
        "agents/%s.md" % name
        for name in AGENTS
        if not (ROOT / "agents" / ("%s.md" % name)).is_file()
    ]
    return missing


def check_agent_frontmatter():
    failures = []
    for name in AGENTS:
        path = ROOT / "agents" / ("%s.md" % name)
        try:
            frontmatter, _body = parse_frontmatter(path)
        except Exception as exc:
            failures.append("%s: %s" % (path.relative_to(ROOT), exc))
            continue

        if set(frontmatter) != {"name", "description", "tools"}:
            failures.append("%s: keys are %s" % (path.relative_to(ROOT), sorted(frontmatter)))
        if frontmatter.get("name") != name:
            failures.append("%s: name does not match filename" % path.relative_to(ROOT))
        if not isinstance(frontmatter.get("description"), str) or not frontmatter["description"]:
            failures.append("%s: missing description" % path.relative_to(ROOT))
        if not isinstance(frontmatter.get("tools"), list) or not frontmatter["tools"]:
            failures.append("%s: tools must be a non-empty YAML list" % path.relative_to(ROOT))
    return failures


def check_agent_body_sections():
    failures = []
    for name in AGENTS:
        path = ROOT / "agents" / ("%s.md" % name)
        _frontmatter, body = parse_frontmatter(path)
        if not required_headings_in_order(body):
            failures.append("%s: missing required H2 headings in order" % path.relative_to(ROOT))
    return failures


def check_agent_evidence_ids():
    failures = []
    for name in AGENTS:
        path = ROOT / "agents" / ("%s.md" % name)
        _frontmatter, body = parse_frontmatter(path)
        payload_sections = section_text(body, "## Input payload") + section_text(
            body, "## Output payload"
        )
        if "evidence_ids" not in payload_sections:
            failures.append("%s: evidence_ids missing from payload sections" % path.relative_to(ROOT))
    return failures


def check_adversarial_verifiers():
    failures = []
    for name, required_strings in ADVERSARIES.items():
        path = ROOT / "agents" / ("%s.md" % name)
        _frontmatter, body = parse_frontmatter(path)
        if "## Block / escalate power" not in body:
            failures.append("%s: missing Block / escalate power section" % path.relative_to(ROOT))
        for required in required_strings:
            if required not in body:
                failures.append("%s: missing %r" % (path.relative_to(ROOT), required))
    return failures


def check_skills():
    failures = []
    for rel_path, required_refs in SKILL_REFS.items():
        path = ROOT / rel_path
        if not path.is_file():
            failures.append("%s: missing" % rel_path)
            continue
        try:
            frontmatter, body = parse_frontmatter(path)
        except Exception as exc:
            failures.append("%s: %s" % (rel_path, exc))
            continue
        if "name" not in frontmatter or "description" not in frontmatter:
            failures.append("%s: missing name or description frontmatter" % rel_path)
        if not ("lib/" in body or "hooks/" in body):
            failures.append("%s: missing lib/ or hooks/ path reference" % rel_path)
        for required in required_refs:
            if required not in body:
                failures.append("%s: missing %s" % (rel_path, required))
    return failures


def check_commands():
    failures = []
    for rel_path in COMMANDS:
        path = ROOT / rel_path
        if not path.is_file():
            failures.append("%s: missing" % rel_path)
            continue
        try:
            frontmatter, _body = parse_frontmatter(path)
        except Exception as exc:
            failures.append("%s: %s" % (rel_path, exc))
            continue
        if "description" not in frontmatter or not frontmatter["description"]:
            failures.append("%s: missing description frontmatter" % rel_path)
    return failures


def check_existing_skills():
    failures = []
    for name in EXISTING_SKILLS:
        skill_dir = ROOT / "skills" / name
        skill_file = skill_dir / "SKILL.md"
        if not skill_dir.is_dir():
            failures.append("skills/%s: missing directory" % name)
        if not skill_file.is_file():
            failures.append("skills/%s/SKILL.md: missing" % name)
    return failures


def run_all_checks():
    checks = [
        ("all 17 agent files exist", check_agent_files_exist),
        ("agent frontmatter parses with name, description, tools", check_agent_frontmatter),
        ("agent body contains required H2 sections", check_agent_body_sections),
        ("agent payload sections include evidence_ids", check_agent_evidence_ids),
        ("adversarial verifiers declare block or escalate power", check_adversarial_verifiers),
        ("six new pod skills exist and cite enforcing paths", check_skills),
        ("six new commands exist with description frontmatter", check_commands),
        ("eight retained Anthropic skill dirs still exist", check_existing_skills),
    ]

    failures = []
    for label, func in checks:
        result = func()
        if result:
            print("FAIL: %s" % label)
            for detail in result:
                print("  - %s" % detail)
            failures.extend("%s: %s" % (label, detail) for detail in result)
        else:
            print("PASS: %s" % label)

    if failures:
        print("FAIL: validate_plugin found %d failure(s)" % len(failures))
    else:
        print("PASS: validate_plugin completed all checks")
    return failures


def test_validate_plugin_contract():
    failures = run_all_checks()
    assert not failures, "\n".join(failures)


def main():
    return 1 if run_all_checks() else 0


if __name__ == "__main__":
    sys.exit(main())
