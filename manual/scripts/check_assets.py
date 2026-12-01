#!/usr/bin/env python3
"""Check the site's static files: size, format, metadata, alt text, references and the size budget.

The site is served from GitHub Pages (1 GB per site) and every image is downloaded by readers, so
new files must stay small (see doc/scripts/build_assets.py, which produces them), must not leak
location or author metadata, must be used by a page, and must have a real alt sentence.
Existing violations on dev are listed in manual/scripts/asset_baseline.json (file rules keyed by the
file's SHA256, so a replaced file must pass again); only new ones fail.

Usage:
    python manual/scripts/check_assets.py [--dist manual/.vitepress/dist] [--max-public-mb 240] [--max-dist-mb 500]
    python manual/scripts/check_assets.py --write-baseline     # accept the current violations
Needs Pillow (uv run --group checks ...).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import quote

from PIL import Image

from check_common import (MANUAL, Violation, file_digest, is_skipped, load_baseline, prose_text, report,
                          source_files, write_baseline)

PUBLIC = MANUAL / "public"
BASELINE = Path(__file__).with_name("asset_baseline.json")
MB = 1024 * 1024
LIMITS = {"image": 500 * 1024, "video": 8 * MB}
MAX_FILE = 20 * MB
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".avif", ".tif", ".tiff", ".bmp"}
VIDEO_SUFFIXES = {".mp4", ".webm", ".mov", ".m4v"}
SOURCE_DOCUMENTS = {".pptx", ".ppt", ".pdf", ".potx", ".key"}
METADATA_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}
REFERENCE_SOURCES = (".md", ".mts", ".ts", ".vue", ".css", ".js", ".mjs")
MIN_ALT_WORDS = 4

EXIF_GPS_IFD = 0x8825
EXIF_AUTHOR_TAGS = {0x013B: "Artist", 0x9C9D: "XPAuthor"}
PNG_AUTHOR_KEYS = ("Author", "Artist")
XMP_GPS = re.compile(rb"exif:GPS(Latitude|Longitude)")
XMP_AUTHOR = re.compile(rb"<dc:creator|tiff:Artist")
XMP_INFO_KEYS = ("XML:com.adobe.xmp", "xmp")  # where Pillow puts decoded (also compressed) XMP
# QuickTime/MP4 atoms with location or author: ©xyz (Android, older iOS), Apple metadata keys (iPhone).
MP4_PERSONAL = {b"\xa9xyz": "location", b"com.apple.quicktime.location": "location",
                b"com.apple.quicktime.author": "author", b"\xa9ART": "artist", b"\xa9aut": "author"}
IMAGE_ERRORS = (OSError, ValueError, SyntaxError, Image.DecompressionBombError)


def public_files() -> list[Path]:
    """Files under manual/public, without the Doxygen HTML that the build generates there."""
    return [path for path in sorted(PUBLIC.rglob("*"))
            if path.is_file() and not is_skipped(path.relative_to(MANUAL).as_posix())]


def relative(path: Path) -> str:
    return path.relative_to(MANUAL).as_posix()


def folder_size(paths: list[Path]) -> int:
    return sum(path.stat().st_size for path in paths)


# ── Per-file rules ───────────────────────────────────────────────────────────────────────────────

def size_violations(path: Path, digest: str) -> list[Violation]:
    """Size and format rules; the subject is the file's digest, so a replaced file is a new violation."""
    size, suffix, name = path.stat().st_size, path.suffix.lower(), relative(path)
    found = []
    if suffix in IMAGE_SUFFIXES and size > LIMITS["image"]:
        found.append(Violation("image-size", name, digest, f"{size / 1024:,.0f} KB > {LIMITS['image'] // 1024} KB"))
    if suffix in VIDEO_SUFFIXES and size > LIMITS["video"]:
        found.append(Violation("video-size", name, digest, f"{size / MB:,.1f} MB > {LIMITS['video'] // MB} MB"))
    if size > MAX_FILE:
        found.append(Violation("file-size", name, digest, f"{size / MB:,.1f} MB > {MAX_FILE // MB} MB"))
    if suffix == ".gif":
        found.append(Violation("gif", name, digest, "GIF: use an MP4 clip (build_assets.py) or a still image"))
    if suffix in SOURCE_DOCUMENTS:
        found.append(Violation("source-document", name, digest, "source decks and PDFs are not published from public/"))
    return found


def xmp_problems(xmp: bytes) -> list[str]:
    return (["XMP GPS"] if XMP_GPS.search(xmp) else []) + (["XMP author"] if XMP_AUTHOR.search(xmp) else [])


def image_metadata_problems(path: Path) -> list[str]:
    """EXIF GPS/author, PNG author keys and decoded XMP, as Pillow reads them."""
    problems = []
    try:
        with Image.open(path) as image:
            exif = image.getexif()
            if exif.get_ifd(EXIF_GPS_IFD) or EXIF_GPS_IFD in exif:
                problems.append("EXIF GPS")
            problems += [f"EXIF {name}" for tag, name in EXIF_AUTHOR_TAGS.items() if exif.get(tag)]
            problems += [f"PNG {key}" for key in PNG_AUTHOR_KEYS if image.info.get(key)]
            for key in XMP_INFO_KEYS:
                if xmp := image.info.get(key):
                    problems += xmp_problems(xmp.encode("utf-8", "replace") if isinstance(xmp, str) else bytes(xmp))
    except IMAGE_ERRORS as error:
        problems.append(f"unreadable image ({type(error).__name__}: {error})")
    return problems


def metadata_problems(path: Path) -> list[str]:
    """GPS or author information left in EXIF, PNG text chunks, XMP or MP4 atoms."""
    data = path.read_bytes()
    if path.suffix.lower() in VIDEO_SUFFIXES:
        return [f"MP4 {kind} ({atom.decode('latin-1')})" for atom, kind in MP4_PERSONAL.items() if atom in data]
    problems = xmp_problems(data)  # uncompressed XMP packets in any container
    if path.suffix.lower() in METADATA_SUFFIXES:
        problems += image_metadata_problems(path)
    return sorted(set(problems))


def metadata_violations(path: Path, digest: str) -> list[Violation]:
    problems = metadata_problems(path) if path.suffix.lower() in METADATA_SUFFIXES | VIDEO_SUFFIXES else []
    return [Violation("image-metadata", relative(path), digest, ", ".join(problems))] if problems else []


# ── Pages: alt text and references ───────────────────────────────────────────────────────────────

IMG_TAG = re.compile(r"<img\b[^>]*>", re.I | re.S)
ALT = re.compile(r"""(?<![:\w-])alt\s*=\s*("([^"]*)"|'([^']*)')""", re.I)
BOUND_ALT = re.compile(r"""[:]alt\s*=|v-bind:alt\s*=""", re.I)
SRC = re.compile(r"""src\s*=\s*("[^"]*"|'[^']*')""", re.I)
MARKDOWN_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)")


def alt_problem(alt: str | None) -> str | None:
    if alt is None:
        return "no alt"
    if len(alt.split()) < MIN_ALT_WORDS:
        return f"alt has fewer than {MIN_ALT_WORDS} words: {alt!r}"
    return None


def alt_violations(page: Path) -> list[Violation]:
    text = prose_text(page.read_text(encoding="utf-8"))
    found = []
    for tag in IMG_TAG.findall(text):
        if BOUND_ALT.search(tag):
            continue  # computed alt text cannot be checked statically
        alt = ALT.search(tag)
        problem = alt_problem(None if alt is None else (alt.group(2) if alt.group(2) is not None else alt.group(3)))
        if problem:
            src = SRC.search(tag)
            found.append(Violation("img-alt", relative(page), src.group(1).strip("\"'") if src else tag[:80], problem))
    for alt, src in MARKDOWN_IMAGE.findall(text):
        if problem := alt_problem(alt or None):
            found.append(Violation("img-alt", relative(page), src, problem))
    return found


def unreferenced_violations(files: list[Path]) -> list[Violation]:
    """Files in public/images and public/videos that no page, config or theme file mentions."""
    corpus = "\n".join(path.read_text(encoding="utf-8", errors="ignore") for path in source_files(REFERENCE_SOURCES))
    found = []
    for path in files:
        name = path.relative_to(PUBLIC).as_posix()
        if not name.startswith(("images/", "videos/")):
            continue
        if name not in corpus and quote(name) not in corpus:
            found.append(Violation("unreferenced", relative(path), "", "not referenced by any page, config or theme"))
    return found


# ── Budgets (not baselined) ──────────────────────────────────────────────────────────────────────

def budget_problems(files: list[Path], max_public_mb: float, dist: Path | None, max_dist_mb: float) -> list[str]:
    problems = []
    public_mb = folder_size(files) / MB
    print(f"[assets] manual/public: {public_mb:,.1f} MB (budget {max_public_mb:,.0f} MB, generated API HTML excluded)")
    if public_mb > max_public_mb:
        problems.append(f"manual/public is {public_mb:,.1f} MB, above the budget of {max_public_mb:,.0f} MB")
    if dist is not None:
        if not dist.is_dir():
            return problems + [f"--dist {dist} is not a folder (build the site first)"]
        dist_mb = folder_size([path for path in dist.rglob("*") if path.is_file()]) / MB
        print(f"[assets] {dist}: {dist_mb:,.1f} MB (cap {max_dist_mb:,.0f} MB)")
        if dist_mb > max_dist_mb:
            problems.append(f"built site is {dist_mb:,.1f} MB, above the cap of {max_dist_mb:,.0f} MB")
    return problems


def collect(files: list[Path]) -> list[Violation]:
    violations: list[Violation] = []
    for path in files:
        digest = file_digest(path)
        violations += size_violations(path, digest) + metadata_violations(path, digest)
    for page in source_files((".md",)):
        violations += alt_violations(page)
    return violations + unreferenced_violations(files)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--dist", type=Path, help="built site to measure (manual/.vitepress/dist)")
    parser.add_argument("--max-public-mb", type=float, default=240, help="budget for manual/public (default 240)")
    parser.add_argument("--max-dist-mb", type=float, default=500, help="cap for the built site (default 500)")
    parser.add_argument("--write-baseline", action="store_true", help="accept all current violations")
    parser.add_argument("--strict-baseline", action="store_true",
                        help="also fail when baseline entries no longer occur (prune it in the same change)")
    args = parser.parse_args()

    files = public_files()
    violations = collect(files)
    if args.write_baseline:
        write_baseline(BASELINE, violations, "Violations of check_assets.py accepted on dev; new files must pass.")
        return 0
    status = report("assets", violations, load_baseline(BASELINE), args.strict_baseline)
    for problem in budget_problems(files, args.max_public_mb, args.dist, args.max_dist_mb):
        print(f"  budget           {problem}")
        status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
