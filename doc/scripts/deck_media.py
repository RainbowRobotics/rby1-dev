"""Read the slides, text and media of a presentation deck (.pptx) without trusting the file.

The source decks come from outside the repository, so they are opened as ZIP archives only: no Office
library is used, nothing inside them is executed or rendered, every entry name is checked before
anything is read, XML with a DOCTYPE is refused in any encoding (entity expansion), the number of
decompressed bytes is capped (ZIP bombs), and broken entries become DeckError instead of tracebacks.
PDF page sizes are checked with poppler's pdfinfo before a page is rendered (huge MediaBox).
Shared by extract_deck_media.py and build_assets.py; both load this file by path because they run
under ``python -I``, which leaves the script folder off sys.path.
"""
from __future__ import annotations

import hashlib
import posixpath
import re
import shutil
import struct
import subprocess
import xml.etree.ElementTree as ET
import xml.parsers.expat
import zipfile
import zlib
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

NS = {
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}
MEDIA_DIR = "ppt/media/"
MAX_XML_BYTES = 32 * 1024 * 1024  # a slide's XML is a few hundred KB; anything larger is not a real slide
CHUNK = 1024 * 1024

MEDIA_TYPES = {
    "image": {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".tif", ".tiff", ".svg"},
    "video": {".mp4", ".m4v", ".mov", ".avi", ".wmv", ".mkv", ".webm", ".mpg", ".mpeg"},
    "audio": {".mp3", ".wav", ".m4a", ".wma", ".aac"},
    "vector": {".emf", ".wmf"},
}
BROWSER_IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp", ".svg"}
# What zipfile raises for corrupt, encrypted, unsupported or overlapping entries.
ZIP_ERRORS = (zipfile.BadZipFile, zlib.error, EOFError, NotImplementedError, RuntimeError, ValueError)
MAX_PDF_PAGE_PX = 4000  # longest side of a rendered PDF page; a slide at 100 dpi is about 1300 px
PDF_TIMEOUT = 600


class DeckError(Exception):
    """The deck is malformed, unsafe, or larger than allowed."""


@dataclass(frozen=True)
class SlideMedia:
    name: str  # file name inside ppt/media, e.g. image12.png
    member: str  # ZIP entry, e.g. ppt/media/image12.png

    @property
    def type(self) -> str:
        return media_type(self.name)


@dataclass(frozen=True)
class Slide:
    number: int  # 1-based position in the slide show, not the slideN.xml file number
    paragraphs: tuple[str, ...]
    notes: tuple[str, ...]
    media: tuple[SlideMedia, ...]
    links: tuple[str, ...]  # external targets (linked videos, web pages)


class ByteBudget:
    """Caps the decompressed bytes read from one deck; ZIP headers are not trusted for sizes."""

    def __init__(self, limit: int) -> None:
        self.limit = limit
        self.used = 0

    def stream(self, deck: zipfile.ZipFile, member: str, limit: int | None = None) -> Iterator[bytes]:
        read = 0
        try:
            with deck.open(member) as entry:
                while chunk := entry.read(CHUNK):
                    read += len(chunk)
                    self.used += len(chunk)
                    if limit is not None and read > limit:
                        raise DeckError(f"{member} is larger than {limit} bytes")
                    if self.used > self.limit:
                        raise DeckError(f"deck exceeds the extraction cap of {self.limit} bytes (at {member})")
                    yield chunk
        except ZIP_ERRORS as error:
            raise DeckError(f"cannot read {member}: {type(error).__name__}: {error}") from error

    def read(self, deck: zipfile.ZipFile, member: str, limit: int | None = None) -> bytes:
        return b"".join(self.stream(deck, member, limit))


def media_type(name: str) -> str:
    suffix = Path(name).suffix.lower()
    return next((kind for kind, suffixes in MEDIA_TYPES.items() if suffix in suffixes), "other")


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(CHUNK):
            digest.update(chunk)
    return digest.hexdigest()


def natural_key(text: str) -> list[int | str]:
    return [int(part) if part.isdigit() else part for part in re.split(r"(\d+)", text)]


def open_deck(path: Path) -> zipfile.ZipFile:
    """Open a .pptx and refuse it when any entry name could escape a folder."""
    try:
        deck = zipfile.ZipFile(path)
    except ZIP_ERRORS as error:
        raise DeckError(f"{path.name} is not a readable ZIP-based deck: {error}") from error
    names = deck.namelist()
    for name in names:
        parts = name.split("/")
        if name.startswith(("/", "\\")) or "\\" in name or re.match(r"[A-Za-z]:", name) or ".." in parts:
            deck.close()
            raise DeckError(f"{path.name}: unsafe entry name {name!r}")
    if len(set(names)) != len(names):  # zipfile would silently read only the last of two equal names
        deck.close()
        raise DeckError(f"{path.name}: duplicate entry names")
    return deck


def _refuse_dtd(*_: object) -> None:
    raise DeckError("declares a DOCTYPE/ENTITY")


def parse_xml(data: bytes, member: str) -> ET.Element:
    """Parse one XML part, refusing any DTD; expat detects the encoding, so UTF-16 parts are covered."""
    guard = xml.parsers.expat.ParserCreate()
    guard.StartDoctypeDeclHandler = guard.EntityDeclHandler = _refuse_dtd
    try:
        guard.Parse(data, True)
        return ET.fromstring(data)
    except DeckError as error:
        raise DeckError(f"{member} {error}; refusing to parse it") from None
    except (xml.parsers.expat.ExpatError, ET.ParseError) as error:
        raise DeckError(f"{member} is not well-formed XML: {error}") from error


def read_xml(deck: zipfile.ZipFile, member: str, budget: ByteBudget) -> ET.Element:
    return parse_xml(budget.read(deck, member, MAX_XML_BYTES), member)


def resolve_target(source_member: str, target: str) -> str | None:
    """ZIP entry that a relationship target points to, or None when it leaves the package."""
    member = target[1:] if target.startswith("/") else posixpath.join(posixpath.dirname(source_member), target)
    member = posixpath.normpath(member)
    return None if member.startswith(("../", "/")) or member == ".." else member


def read_relationships(deck: zipfile.ZipFile, member: str, budget: ByteBudget) -> dict[str, tuple[str, str, bool]]:
    """rId -> (type, target, external) for one part; parts without a .rels file have none."""
    rels_member = posixpath.join(posixpath.dirname(member), "_rels", posixpath.basename(member) + ".rels")
    if rels_member not in deck.NameToInfo:
        return {}
    relationships = {}
    for rel in read_xml(deck, rels_member, budget).findall("rel:Relationship", NS):
        external = rel.get("TargetMode") == "External"
        relationships[rel.get("Id", "")] = (rel.get("Type", ""), rel.get("Target", ""), external)
    return relationships


def paragraphs(root: ET.Element) -> tuple[str, ...]:
    """Visible text paragraphs, without the slide-number field."""
    result = []
    for paragraph in root.iter(f"{{{NS['a']}}}p"):
        pieces = []
        for child in paragraph:
            tag = child.tag.rsplit("}", 1)[-1]
            if tag == "fld" and child.get("type") == "slidenum":
                continue
            if tag == "br":
                pieces.append(" ")
            elif tag in ("r", "fld"):
                pieces.extend(text.text or "" for text in child.iter(f"{{{NS['a']}}}t"))
        text = re.sub(r"\s+", " ", "".join(pieces)).strip()
        if text:
            result.append(text)
    return tuple(result)


def slide_members(deck: zipfile.ZipFile, budget: ByteBudget) -> list[str]:
    """Slide XML entries in slide-show order (presentation.xml sldIdLst), hidden slides included."""
    presentation = "ppt/presentation.xml"
    if presentation not in deck.NameToInfo:
        raise DeckError("no ppt/presentation.xml: not a PowerPoint deck")
    relationships = read_relationships(deck, presentation, budget)
    members = []
    for slide_id in read_xml(deck, presentation, budget).iterfind("p:sldIdLst/p:sldId", NS):
        _, target, external = relationships.get(slide_id.get(f"{{{NS['r']}}}id", ""), ("", "", True))
        member = None if external else resolve_target(presentation, target)
        if member and member in deck.NameToInfo:
            members.append(member)
    return members


def read_slide(deck: zipfile.ZipFile, number: int, member: str, budget: ByteBudget) -> Slide:
    relationships = read_relationships(deck, member, budget)
    media: dict[str, SlideMedia] = {}
    links: set[str] = set()
    notes: tuple[str, ...] = ()
    for rel_type, target, external in relationships.values():
        if external:
            links.add(target)
            continue
        resolved = resolve_target(member, target)
        if resolved is None:
            continue
        if resolved.startswith(MEDIA_DIR) and resolved in deck.NameToInfo:
            name = posixpath.basename(resolved)
            if name in media and media[name].member != resolved:
                raise DeckError(f"slide {number} uses two media named {name} ({media[name].member}, {resolved})")
            media[name] = SlideMedia(name, resolved)
        elif rel_type.endswith("/notesSlide") and resolved in deck.NameToInfo:
            notes = paragraphs(read_xml(deck, resolved, budget))
    ordered = tuple(media[name] for name in sorted(media, key=natural_key))
    return Slide(number, paragraphs(read_xml(deck, member, budget)), notes, ordered, tuple(sorted(links)))


def read_slides(deck: zipfile.ZipFile, budget: ByteBudget) -> list[Slide]:
    """All slides; refuses a deck whose slides use two different media entries with the same file name,
    because media are named by file name in the work folder and in selection.yml."""
    slides = [read_slide(deck, number, member, budget)
              for number, member in enumerate(slide_members(deck, budget), start=1)]
    members: dict[str, str] = {}
    for slide in slides:
        for media in slide.media:
            if members.setdefault(media.name, media.member) != media.member:
                raise DeckError(f"two media entries are named {media.name} ({members[media.name]}, {media.member})")
    return slides


def find_slide_media(deck: zipfile.ZipFile, slide: int, name: str, budget: ByteBudget) -> SlideMedia:
    """The media `name` as referenced by slide `slide`; fails when that slide does not use it."""
    members = slide_members(deck, budget)
    if not 1 <= slide <= len(members):
        raise DeckError(f"slide {slide} does not exist (deck has {len(members)} slides)")
    for media in read_slide(deck, slide, members[slide - 1], budget).media:
        if media.name == name:
            return media
    raise DeckError(f"slide {slide} does not reference media {name!r}")


# ── PDF pages ────────────────────────────────────────────────────────────────────────────────────

def check_pdf_pages(path: Path, first: int, last: int, dpi: int) -> int:
    """Number of pages in [first, last]; refuses pages that would render above MAX_PDF_PAGE_PX."""
    pdfinfo = shutil.which("pdfinfo")
    if not pdfinfo:
        raise DeckError("pdfinfo (poppler-utils) is needed to check the PDF page sizes")
    # An absolute path: a relative name starting with '-' would be read as an option.
    result = subprocess.run([pdfinfo, "-f", str(first), "-l", str(last), str(path.resolve())],
                            capture_output=True, timeout=PDF_TIMEOUT, check=False)
    if result.returncode != 0:
        raise DeckError(f"pdfinfo cannot read {path.name}: {result.stderr.decode('utf-8', 'replace').strip()}")
    sizes = re.findall(rb"^Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+) pts", result.stdout, re.M)
    for page, width, height in sizes:
        side = max(float(width), float(height)) * dpi / 72
        if side > MAX_PDF_PAGE_PX:
            raise DeckError(f"{path.name} page {int(page)} would render {side:,.0f} px wide at {dpi} dpi "
                            f"(limit {MAX_PDF_PAGE_PX} px)")
    return len(sizes)


# ── Image size from the file header (stdlib only: the media is not decoded) ─────────────────────

def _jpeg_orientation(app1: bytes) -> int:
    if not app1.startswith(b"Exif\0\0") or len(app1) < 14:
        return 1
    tiff = app1[6:]
    endian = "<" if tiff[:2] == b"II" else ">"
    try:
        (ifd,) = struct.unpack_from(endian + "I", tiff, 4)
        (count,) = struct.unpack_from(endian + "H", tiff, ifd)
        for index in range(count):
            tag, _, _, value = struct.unpack_from(endian + "HHIH", tiff, ifd + 2 + 12 * index)
            if tag == 0x0112:
                return value
    except struct.error:
        pass
    return 1


def _jpeg_size(data: bytes) -> tuple[int, int] | None:
    position, orientation = 2, 1
    while position + 4 <= len(data):
        if data[position] != 0xFF:
            return None
        marker = data[position + 1]
        (length,) = struct.unpack_from(">H", data, position + 2)
        if marker == 0xE1:
            orientation = _jpeg_orientation(data[position + 4:position + 2 + length])
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            height, width = struct.unpack_from(">HH", data, position + 5)
            # Orientations 5-8 rotate by 90 degrees: viewers (and build_assets.py) show it swapped.
            return (height, width) if orientation in (5, 6, 7, 8) else (width, height)
        position += 2 + length
    return None


def image_size(header: bytes) -> tuple[int, int] | None:
    """(width, height) as displayed, from the first bytes of a PNG/JPEG/GIF/BMP/WebP file."""
    try:
        if header.startswith(b"\x89PNG\r\n\x1a\n"):
            return struct.unpack_from(">II", header, 16)
        if header[:6] in (b"GIF87a", b"GIF89a"):
            return struct.unpack_from("<HH", header, 6)
        if header.startswith(b"BM"):
            width, height = struct.unpack_from("<ii", header, 18)
            return width, abs(height)
        if header.startswith(b"RIFF") and header[8:12] == b"WEBP":
            chunk = header[12:16]
            if chunk == b"VP8 ":
                width, height = struct.unpack_from("<HH", header, 26)
                return width & 0x3FFF, height & 0x3FFF
            if chunk == b"VP8L":
                bits = int.from_bytes(header[21:25], "little")
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
            if chunk == b"VP8X":
                return int.from_bytes(header[24:27], "little") + 1, int.from_bytes(header[27:30], "little") + 1
        if header.startswith(b"\xff\xd8"):
            return _jpeg_size(header)
    except struct.error:
        return None
    return None
