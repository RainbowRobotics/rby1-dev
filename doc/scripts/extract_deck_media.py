#!/usr/bin/env python3
"""Extract the slide media of training/service decks into a work folder for selecting manual images.

The decks hold far more media than the manual can use (about 1.5 GB, mostly photos and clips), and
their file names (image12.png) say nothing. This tool writes every slide-referenced media file as
sNN_<media> (NN = first slide that uses it), a manifest.json (slide text, media per slide with size,
dimensions and type, the deck's SHA256 for selection.yml) and a contact.html sheet to browse them.
The originals and the extracted media never go into the repository: the output folder must be
outside any git work tree, and only the processed outputs of build_assets.py are committed.

The decks are untrusted input (see deck_media.py): .pptx files are read with zipfile only, and only
entries with a known image/video/audio/vector suffix are written (others are listed in the manifest);
PDF pages are rendered with poppler's pdftoppm when it is installed, after pdfinfo has checked their
size. Run it with ``python -I``. Each deck gets its own folder <stem>-<format>; a failed run removes
the deck's manifest.json and contact.html, so they never describe media of another run.

Usage:
    python -I doc/scripts/extract_deck_media.py DECK.pptx [DECK.pdf ...] [--out DIR]
Output root: --out, else $RBY1_ASSET_WORK, else ~/rby1-manual-assets.
Re-running on the same deck rewrites the same files and removes media files it no longer produces.
"""
from __future__ import annotations

import argparse
import filecmp
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = Path.home() / "rby1-manual-assets"
DEFAULT_MAX_MB = 1024
OUTPUT_FILE = re.compile(r"^s\d+_.+")
HEADER_BYTES = 1024 * 1024  # enough for JPEG EXIF/ICC segments before the frame header


def load_deck_media() -> ModuleType:
    """Load the sibling deck_media.py by path: ``python -I`` leaves the script folder off sys.path."""
    spec = importlib.util.spec_from_file_location("deck_media", Path(__file__).with_name("deck_media.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["deck_media"] = module  # dataclasses look their module up here
    spec.loader.exec_module(module)
    return module


dm = load_deck_media()


@dataclass
class MediaRecord:
    name: str
    file: str | None  # None: not written (unknown type, such as .html or .bin)
    type: str
    bytes: int
    width: int | None
    height: int | None
    slides: list[int] = field(default_factory=list)

    def as_json(self) -> dict:
        return {"name": self.name, "file": self.file, "type": self.type, "bytes": self.bytes,
                "width": self.width, "height": self.height, "slides": self.slides}


@dataclass
class SlideRecord:
    slide: int
    paragraphs: list[str]
    notes: list[str]
    media: list[MediaRecord]
    links: list[str]

    def as_json(self) -> dict:
        return {"slide": self.slide, "paragraphs": self.paragraphs, "notes": self.notes,
                "media": [media.as_json() for media in self.media], "links": self.links}


# ── Output folder ────────────────────────────────────────────────────────────────────────────────

def outside_git_problem(path: Path) -> str | None:
    """Why deck media must not be written to `path` (already resolved), or None."""
    if path == ROOT or ROOT in path.parents:
        return f"refusing to write deck media inside the repository: {path}"
    for folder in (path, *path.parents):
        if (folder / ".git").exists():
            return f"refusing to write deck media inside a git work tree ({folder}): {path}"
    return None


def output_root(cli_value: Path | None) -> Path:
    out = (cli_value or Path(os.environ.get("RBY1_ASSET_WORK") or DEFAULT_OUT)).expanduser().resolve()
    if problem := outside_git_problem(out):
        raise SystemExit(problem)
    return out


def deck_slug(path: Path) -> str:
    """Folder name for a deck: lower-case stem (Hangul kept) plus the format, e.g. quick_start_guide-pptx,
    so a .pptx and a .pdf with the same stem never share (and wipe) one folder."""
    stem = re.sub(r"[^\w]+", "-", path.stem.lower()).strip("-_") or "deck"
    return f"{stem}-{path.suffix.lower().lstrip('.')}"


def prepare_folder(folder: Path) -> None:
    """Create the deck folder (only once the deck has been validated) and drop the old manifest."""
    if folder.is_symlink():
        raise dm.DeckError(f"{folder} is a symbolic link; refusing to write through it")
    folder.mkdir(parents=True, exist_ok=True)
    if problem := outside_git_problem(folder.resolve()):
        raise dm.DeckError(problem)
    for name in ("manifest.json", "contact.html"):
        (folder / name).unlink(missing_ok=True)


def safe_file_name(name: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", name)


def write_if_changed(path: Path, data: bytes) -> None:
    if not path.exists() or path.read_bytes() != data:
        path.write_bytes(data)


def remove_stale(folder: Path, produced: set[str]) -> None:
    for entry in folder.iterdir():
        if entry.is_file() and OUTPUT_FILE.match(entry.name) and entry.name not in produced:
            entry.unlink()


# ── .pptx ────────────────────────────────────────────────────────────────────────────────────────

def copy_media(deck, member: str, target: Path, budget) -> tuple[int, bytes]:
    """Stream one ZIP entry to `target` (only when its bytes differ); returns (size, header bytes)."""
    temporary = target.with_name(target.name + ".part")
    temporary.unlink(missing_ok=True)  # never write through a planted .part link
    size, header = 0, b""
    try:
        with temporary.open("wb") as stream:
            for chunk in budget.stream(deck, member):
                if len(header) < HEADER_BYTES:
                    header += chunk[:HEADER_BYTES - len(header)]
                stream.write(chunk)
                size += len(chunk)
    except BaseException:
        temporary.unlink(missing_ok=True)
        raise
    if target.exists() and filecmp.cmp(target, temporary, shallow=False):
        temporary.unlink()
    else:
        temporary.replace(target)
    return size, header


def skipped_media(deck, media) -> MediaRecord:
    """A referenced entry of unknown type: listed, not written (it could be HTML or a script)."""
    size = deck.getinfo(media.member).file_size  # header value, for information only
    return MediaRecord(media.name, None, media.type, size, None, None)


def extract_pptx(path: Path, folder: Path, max_bytes: int) -> list[SlideRecord]:
    budget = dm.ByteBudget(max_bytes)
    with dm.open_deck(path) as deck:
        slides = dm.read_slides(deck, budget)
        prepare_folder(folder)
        width = max(2, len(str(len(slides))))
        records: dict[str, MediaRecord] = {}
        for slide in slides:
            for media in slide.media:
                if media.name in records:
                    records[media.name].slides.append(slide.number)
                    continue
                if media.type == "other":
                    records[media.name] = skipped_media(deck, media)
                    records[media.name].slides.append(slide.number)
                    continue
                file_name = f"s{slide.number:0{width}d}_{safe_file_name(media.name)}"
                size, header = copy_media(deck, media.member, folder / file_name, budget)
                dims = dm.image_size(header) if media.type == "image" else None
                records[media.name] = MediaRecord(media.name, file_name, media.type, size,
                                                  *(dims or (None, None)), slides=[slide.number])
    return [SlideRecord(slide.number, list(slide.paragraphs), list(slide.notes),
                        [records[media.name] for media in slide.media], list(slide.links))
            for slide in slides]


# ── .pdf ─────────────────────────────────────────────────────────────────────────────────────────

def pdf_text_pages(path: Path) -> list[list[str]]:
    """Paragraphs per page from pdftotext (empty when pdftotext is missing or fails: text is a hint only)."""
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        return []
    result = subprocess.run([pdftotext, "-layout", "-enc", "UTF-8", str(path.resolve()), "-"],
                            capture_output=True, check=False, timeout=dm.PDF_TIMEOUT)
    if result.returncode != 0:
        print(f"[extract] {path.name}: pdftotext failed; pages are listed without text")
        return []
    pages = result.stdout.decode("utf-8", "replace").split("\f")
    return [[re.sub(r"\s+", " ", block).strip() for block in re.split(r"\n\s*\n", page) if block.strip()]
            for page in pages]


def extract_pdf(path: Path, folder: Path, max_bytes: int, dpi: int, max_pages: int) -> list[SlideRecord] | None:
    pdftoppm = shutil.which("pdftoppm")
    if not pdftoppm:
        print(f"[extract] {path.name}: pdftoppm not found (install poppler-utils); PDF skipped")
        return None
    dm.check_pdf_pages(path, 1, max_pages, dpi)
    prepare_folder(folder)
    with tempfile.TemporaryDirectory(dir=folder) as work:
        # Absolute path: a relative name starting with '-' would be read as an option.
        subprocess.run([pdftoppm, "-r", str(dpi), "-l", str(max_pages), "-png", str(path.resolve()),
                        str(Path(work) / "p")], check=True, timeout=1800)
        pages = sorted(Path(work).glob("p-*.png"), key=lambda page: dm.natural_key(page.name))
        total = sum(page.stat().st_size for page in pages)
        if total > max_bytes:
            raise dm.DeckError(f"{path.name}: rendered pages take {total} bytes, above the cap of {max_bytes}")
        texts = pdf_text_pages(path)
        width = max(2, len(str(len(pages))))
        records = []
        for number, page in enumerate(pages, start=1):
            file_name = f"s{number:0{width}d}_page.png"
            data = page.read_bytes()
            write_if_changed(folder / file_name, data)
            media = MediaRecord(f"page{number}.png", file_name, "image", len(data),
                                *(dm.image_size(data[:64]) or (None, None)), slides=[number])
            records.append(SlideRecord(number, texts[number - 1] if number <= len(texts) else [], [], [media], []))
    return records


# ── Manifest and contact sheet ───────────────────────────────────────────────────────────────────

def manifest(path: Path, sha256: str, slides: list[SlideRecord]) -> dict:
    unique = {media.name: media for slide in slides for media in slide.media}
    ordered = sorted(unique.values(), key=lambda media: (media.slides[0], dm.natural_key(media.name)))
    return {
        "deck": path.name,
        "sha256": sha256,
        "bytes": path.stat().st_size,
        "format": path.suffix.lower().lstrip("."),
        "slides": [slide.as_json() for slide in slides],
        "media": [media.as_json() for media in ordered],
    }


def kib(size: int) -> str:
    return f"{size / 1024:,.0f} KB" if size < 1024 * 1024 else f"{size / 1024 / 1024:,.1f} MB"


def media_html(media: MediaRecord, slide: int) -> str:
    dims = f"{media.width}×{media.height}, " if media.width else ""
    others = [str(number) for number in media.slides if number != slide]
    also = f"<br>also on slide {', '.join(others)}" if others else ""
    if media.file is None:
        label = html.escape(media.name)
        return (f'<figure class="file">{label}<figcaption>not extracted: unknown media type, '
                f"{kib(media.bytes)}{also}</figcaption></figure>")
    name = html.escape(media.file)
    caption = f"{name}<br>{media.type}, {dims}{kib(media.bytes)}{also}"
    suffix = Path(media.file).suffix.lower()
    if suffix == ".svg":  # shown through <img> only: opened as a page, an SVG could run its scripts
        return f'<figure><img src="{name}" loading="lazy" alt="{name}"><figcaption>{caption}</figcaption></figure>'
    if suffix in dm.BROWSER_IMAGES:
        return (f'<figure><a href="{name}"><img src="{name}" loading="lazy" alt="{name}"></a>'
                f"<figcaption>{caption}</figcaption></figure>")
    return f'<figure class="file"><a href="{name}">{name}</a><figcaption>{caption}</figcaption></figure>'


def contact_sheet(data: dict, slides: list[SlideRecord]) -> str:
    sections = []
    for slide in slides:
        text = "".join(f"<p>{html.escape(paragraph)}</p>" for paragraph in slide.paragraphs)
        notes = "".join(f"<p>{html.escape(paragraph)}</p>" for paragraph in slide.notes)
        links = "".join(f"<li>{html.escape(link)}</li>" for link in slide.links)
        sections.append(
            f'<section id="s{slide.slide}"><h2>Slide {slide.slide}</h2>'
            f'<div class="text">{text or "<p><em>(no text)</em></p>"}</div>'
            + (f'<details><summary>Notes</summary>{notes}</details>' if notes else "")
            + (f"<p>External links:</p><ul>{links}</ul>" if links else "")
            + f'<div class="media">{"".join(media_html(media, slide.slide) for media in slide.media)}</div></section>')
    title = html.escape(data["deck"])
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{ font: 14px/1.4 system-ui, sans-serif; margin: 16px; background: #fff; color: #222; }}
section {{ border-top: 1px solid #ccc; padding: 8px 0 16px; }}
h2 {{ margin: 4px 0; }} .text p {{ margin: 2px 0; }}
.media {{ display: flex; flex-wrap: wrap; gap: 12px; margin-top: 8px; }}
figure {{ margin: 0; width: 240px; font-size: 12px; word-break: break-all; }}
figure img {{ max-width: 240px; max-height: 180px; border: 1px solid #ddd; background: #f4f4f4; }}
figure.file {{ padding: 8px; border: 1px dashed #bbb; }}
</style></head><body>
<h1>{title}</h1>
<p>SHA256 <code>{data["sha256"]}</code> · {len(data["slides"])} slides · {len(data["media"])} media files</p>
{"".join(sections)}
</body></html>
"""


# ── Driver ───────────────────────────────────────────────────────────────────────────────────────

def extract_deck(path: Path, out: Path, args: argparse.Namespace) -> bool:
    folder = out / deck_slug(path)
    max_bytes = args.max_mb * 1024 * 1024
    if path.suffix.lower() == ".pdf":
        slides = extract_pdf(path, folder, max_bytes, args.pdf_dpi, args.max_pdf_pages)
        if slides is None:
            return True
    else:
        slides = extract_pptx(path, folder, max_bytes)
    data = manifest(path, dm.sha256_file(path), slides)
    write_if_changed(folder / "manifest.json", (json.dumps(data, ensure_ascii=False, indent=1) + "\n").encode())
    write_if_changed(folder / "contact.html", contact_sheet(data, slides).encode())
    remove_stale(folder, {media["file"] for media in data["media"] if media["file"]})
    total = sum(media["bytes"] for media in data["media"] if media["file"])
    print(f"[extract] {path.name}: {len(slides)} slides, {len(data['media'])} media ({kib(total)}) -> {folder}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("decks", nargs="+", type=Path, help=".pptx or .pdf source decks")
    parser.add_argument("--out", type=Path, help=f"output root (default: $RBY1_ASSET_WORK or {DEFAULT_OUT})")
    parser.add_argument("--max-mb", type=int, default=DEFAULT_MAX_MB,
                        help=f"cap on the bytes extracted per deck, in MB (default {DEFAULT_MAX_MB})")
    parser.add_argument("--pdf-dpi", type=int, default=100, help="resolution of rendered PDF pages (default 100)")
    parser.add_argument("--max-pdf-pages", type=int, default=400, help="render at most this many PDF pages")
    args = parser.parse_args()

    out = output_root(args.out)
    slugs: dict[str, Path] = {}
    failed = False
    for path in args.decks:
        slug = deck_slug(path)
        if slug in slugs:
            raise SystemExit(f"{path} and {slugs[slug]} would share the output folder {slug}; rename one")
        slugs[slug] = path
        if path.suffix.lower() not in (".pptx", ".pdf"):
            print(f"[extract] {path}: only .pptx and .pdf are supported")
            failed = True
            continue
        try:
            extract_deck(path, out, args)
        except (dm.DeckError, subprocess.SubprocessError, OSError) as error:
            print(f"[extract] {path.name}: FAILED: {error}")
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
