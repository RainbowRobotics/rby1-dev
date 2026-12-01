#!/usr/bin/env python3
"""Check the wording of the hand-written pages: English only, real joint names, glossary terms.

Pages are being translated from Korean training and service decks, which use other names than the
SDK and the robot (bare `arm_6`, "master arm", "Samples tab", ...). This check keeps those out:
- Hangul in manual/**/*.md (legal/ is exempt: licence texts are quoted as published);
- a bare joint name such as arm_6 (the real names are right_arm_6, left_arm_6, *_arm_6);
- "master arm" in prose (the option is the leader arm; code and file names keep the old name). A line
  that also names the leader arm explains the old name and passes, as does the redirect stub
  options/master_arm.md that keeps the old URL working;
- the banned phrases of doc/assets/terms.yml.
Existing hits on dev are listed in manual/scripts/content_baseline.json; only new ones fail.

Usage:
    python manual/scripts/check_content.py                    # needs PyYAML (uv run --group checks ...)
    python manual/scripts/check_content.py --write-baseline   # accept the current hits
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import yaml

from check_common import (INLINE_CODE, MANUAL, Violation, fence_mask, load_baseline, report, source_files,
                          write_baseline)

BASELINE = Path(__file__).with_name("content_baseline.json")
TERMS = MANUAL.parent / "doc" / "assets" / "terms.yml"
HANGUL_EXEMPT = ("legal/",)
MASTER_ARM_EXEMPT = ("options/master_arm.md",)  # redirect stub for the old URL

HANGUL = re.compile(r"[ᄀ-ᇿ㄰-㆏ꥠ-꥿가-힯ힰ-퟿]")
# Link targets, bare URLs, src/href attributes and $withBase(...) paths: file names may say arm_6.
LINK_TARGETS = re.compile(r"\]\([^)]*\)|https?://\S+|\b(?:src|href)\s*=\s*(\"[^\"]*\"|'[^']*')|\$withBase\([^)]*\)")
# A joint name needs its side: right_arm_6, left_arm_6 or *_arm_6 (the '_' before 'arm' is enough).
BARE_JOINT = re.compile(r"(?<![\w*/.\-])arm_[0-6](?![\w]|\.[A-Za-z0-9])")
MASTER_ARM = re.compile(r"\bmaster[ \-]arms?\b", re.I)
LEADER_ARM = re.compile(r"\bleader[ \-]arms?\b", re.I)


@dataclass(frozen=True)
class Line:
    path: str  # relative to manual/
    text: str
    in_fence: bool

    def prose(self) -> str:
        """The line without inline code and link targets (where file and class names live)."""
        return LINK_TARGETS.sub(" ", INLINE_CODE.sub(" ", self.text))

    def without_links(self) -> str:
        return LINK_TARGETS.sub(" ", self.text)


def page_lines(page: Path) -> list[Line]:
    relative = page.relative_to(MANUAL).as_posix()
    texts = page.read_text(encoding="utf-8").splitlines()
    return [Line(relative, text, fenced) for text, fenced in zip(texts, fence_mask(texts), strict=True)]


def names_master_arm(line: Line) -> bool:
    """'master arm' in prose, unless the line explains it as the old name of the leader arm."""
    prose = line.prose()
    return (not line.in_fence and not line.path.startswith(MASTER_ARM_EXEMPT)
            and MASTER_ARM.search(prose) is not None and LEADER_ARM.search(prose) is None)


def banned_phrases(path: Path) -> list[tuple[str, str]]:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return [(str(item["phrase"]), str(item.get("use", ""))) for item in data.get("banned", [])]


def line_violations(line: Line, banned: list[tuple[str, str]]) -> list[Violation]:
    subject = line.text.strip()
    found = []
    if HANGUL.search(line.text) and not line.path.startswith(HANGUL_EXEMPT):
        found.append(Violation("hangul", line.path, subject, f"Hangul: {subject[:100]}"))
    if not line.in_fence and (match := BARE_JOINT.search(line.without_links())):
        found.append(Violation("joint-name", line.path, subject,
                               f"{match.group()} without a side (right_/left_/*_): {subject[:100]}"))
    if names_master_arm(line):
        found.append(Violation("master-arm", line.path, subject, f"use 'leader arm': {subject[:100]}"))
    lowered = line.text.lower()
    for phrase, use in banned:
        if phrase.lower() in lowered:
            found.append(Violation("banned-phrase", line.path, subject, f"{phrase!r} -> {use}: {subject[:80]}"))
    return found


def collect() -> list[Violation]:
    banned = banned_phrases(TERMS)
    violations: list[Violation] = []
    for page in source_files((".md",)):
        for line in page_lines(page):
            violations += line_violations(line, banned)
    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write-baseline", action="store_true", help="accept all current hits")
    parser.add_argument("--strict-baseline", action="store_true",
                        help="also fail when baseline entries no longer occur (prune it in the same change)")
    args = parser.parse_args()

    violations = collect()
    if args.write_baseline:
        write_baseline(BASELINE, violations, "Hits of check_content.py accepted on dev (exact line text); new lines must pass.")
        return 0
    return report("content", violations, load_baseline(BASELINE), args.strict_baseline)


if __name__ == "__main__":
    sys.exit(main())
