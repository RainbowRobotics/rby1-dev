"""Shared parts of check_assets.py and check_content.py: which files are pages, code fences, the baseline.

A baseline lists the violations that already exist on dev, so a new check can gate new work without
first fixing every old page. Each violation is keyed by (rule, path, subject) without line numbers,
so editing other lines of a page does not invalidate it; for a file rule the subject is the file's
SHA256, so a replaced (for example larger) file is a new violation. Regenerate it with
--write-baseline only when a violation is accepted on purpose; fixed entries are reported, and
--strict-baseline (used in CI) fails until the file is pruned.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path

MANUAL = Path(__file__).resolve().parent.parent
# Written by generate_reference.py at build time (keep in sync with manual/.gitignore): the API
# pages are fixed at their source, so they are not checked here.
GENERATED = ("sdk/python", "sdk/cpp", "sdk/protos/generated", "hardware/generated", "public/sdk/cpp/raw-api")
SKIPPED = ("node_modules", ".vitepress/dist", ".vitepress/cache")


@dataclass(frozen=True, order=True)
class Violation:
    rule: str
    path: str  # relative to manual/
    subject: str  # what is wrong, stable across edits elsewhere in the file (a line's text, a src, ...)
    detail: str = ""  # shown to the reader, not part of the key

    @property
    def key(self) -> tuple[str, str, str]:
        return self.rule, self.path, self.subject


# An opening fence may be indented (list items) or quoted; a backtick fence's info string has no backtick.
FENCE = re.compile(r"^[ \t>]*(`{3,}|~{3,})(.*)$")
INLINE_CODE = re.compile(r"(`+)(.+?)\1")
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)


def fence_mask(lines: list[str]) -> list[bool]:
    """True for each line that belongs to a fenced code block, fence lines included (CommonMark rules:
    only a fence of the same character, at least as long and without an info string, closes it)."""
    mask: list[bool] = []
    opening: str | None = None
    for line in lines:
        match = FENCE.match(line)
        if opening is None:
            opens = match is not None and not (match.group(1)[0] == "`" and "`" in match.group(2))
            if opens:
                opening = match.group(1)
            mask.append(opens)
            continue
        mask.append(True)
        if match and match.group(1)[0] == opening[0] and len(match.group(1)) >= len(opening) \
                and not match.group(2).strip():
            opening = None
    return mask


def prose_text(text: str) -> str:
    """Page text without fenced blocks, HTML comments and inline code (examples, not content)."""
    lines = text.splitlines()
    kept = "\n".join("" if fenced else line for line, fenced in zip(lines, fence_mask(lines), strict=True))
    return INLINE_CODE.sub(" ", HTML_COMMENT.sub(" ", kept))


def file_digest(path: Path) -> str:
    """Content identity of a file for a baseline subject."""
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def is_skipped(relative: str) -> bool:
    return any(relative == prefix or relative.startswith(prefix + "/") for prefix in GENERATED + SKIPPED)


def source_files(suffixes: Iterable[str], root: Path = MANUAL, include_public: bool = False) -> Iterator[Path]:
    """Hand-written site sources under manual/ with these suffixes, in a stable order."""
    suffixes = tuple(suffixes)
    for path in sorted(root.rglob("*")):
        relative = path.relative_to(root).as_posix()
        if not path.is_file() or not path.name.endswith(suffixes) or is_skipped(relative):
            continue
        if not include_public and relative.startswith("public/"):
            continue
        yield path


def load_baseline(path: Path) -> set[tuple[str, str, str]]:
    if not path.exists():
        return set()
    items = json.loads(path.read_text(encoding="utf-8"))["violations"]
    return {(item["rule"], item["path"], item["subject"]) for item in items}


def write_baseline(path: Path, violations: list[Violation], about: str) -> None:
    # One violation per line, so a review of the baseline diff shows exactly what was accepted.
    items = [json.dumps({"rule": v.rule, "path": v.path, "subject": v.subject}, ensure_ascii=False)
             for v in sorted({v.key: v for v in violations}.values())]
    body = ",\n  ".join(items)
    path.write_text(f'{{\n "about": {json.dumps(about)},\n "violations": [\n  {body}\n ]\n}}\n', encoding="utf-8")
    print(f"[baseline] wrote {len(items)} accepted violations to {path.relative_to(MANUAL.parent)}")


def report(name: str, violations: list[Violation], baseline: set[tuple[str, str, str]],
           strict_baseline: bool = False) -> int:
    """Print new violations (exit 1 if any) and baseline entries that no longer occur (exit 1 if strict)."""
    unique = sorted({v.key: v for v in violations}.values())
    new = [v for v in unique if v.key not in baseline]
    gone = sorted(baseline - {v.key for v in unique})
    print(f"[{name}] {len(unique)} violations, {len(unique) - len(new)} in the baseline, {len(new)} new")
    for violation in new:
        print(f"  {violation.rule:<16} {violation.path}: {violation.detail or violation.subject}")
    if gone:
        print(f"[{name}] {len(gone)} baseline entries are fixed; refresh the baseline with --write-baseline:")
        for rule, path, subject in gone[:20]:
            print(f"  fixed {rule:<16} {path}: {subject[:100]}")
    return 1 if new or (strict_baseline and gone) else 0
