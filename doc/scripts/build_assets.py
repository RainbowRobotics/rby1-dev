#!/usr/bin/env python3
"""Build the manual images and clips listed in doc/assets/selection.yml from the source decks.

The decks are not in the repository (hundreds of MB, internal content), so the repository keeps
only the selection (deck name + SHA256, slide, media, edits) and the small published outputs. This
tool makes those outputs reproducible: it reads each media file straight from the deck ZIP, applies
rotate -> crop -> blur -> numbered markers -> resize, removes all metadata (EXIF/GPS, XMP, ICC after converting
to sRGB) and writes size-capped files:

    photo                WebP q78 (stepped down to fit), <= 1600 px, <= 250 KB
    screenshot, lineart  8-bit PNG or lossless WebP (by the out extension), <= 200 KB
    video                H.264 MP4 yuv420p, +faststart, no audio, <= 720p, CRF 28, <= 20 s, <= 4 MB,
                         plus a WebP poster <name>.poster.webp

Untrusted deck bytes only reach the decoders that the entry's kind allows: Pillow is limited to
PNG/JPEG/GIF/BMP/WebP/TIFF (no EPS, which Pillow would hand to Ghostscript), and ffmpeg to local files
in common container formats (no playlists or concat lists that could fetch other files or URLs).

--check rebuilds into a temporary folder and compares with the committed files (decoded pixels for
images, both on average and per pixel, so a missing blur box is found; size within a tolerance for
clips). Without the decks (no --src and no $RBY1_DOCS_SRC, as
in CI) it only checks that every output exists. Run it with ``python -I`` (the decks are untrusted).

Usage:
    uv run --group assets python -I doc/scripts/build_assets.py --src DECK_FOLDER [--only ID ...]
    uv run --group checks python -I doc/scripts/build_assets.py --check     # CI: decks absent
"""
from __future__ import annotations

import argparse
import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from types import ModuleType
from typing import Any

import yaml
from PIL import Image, ImageChops, ImageCms, ImageDraw, ImageFilter, ImageFont, ImageOps, ImageStat

ROOT = Path(__file__).resolve().parents[2]
SELECTION = ROOT / "doc" / "assets" / "selection.yml"

KB = 1024
SIZE_LIMIT = {"photo": 250 * KB, "screenshot": 200 * KB, "lineart": 200 * KB, "video": 4 * KB * KB}
MAX_WIDTH = {"photo": 1600, "screenshot": 1600, "lineart": 1600, "video": 1280}
PHOTO_QUALITIES = (78, 72, 66, 60, 54, 48)
PALETTE_COLOURS = (256, 128, 64, 32, 16)
VIDEO_CRFS = (28, 30, 32, 34, 36)
MAX_CLIP_SECONDS = 20.0
MAX_VIDEO_HEIGHT = 720
MAX_FPS = 30
BRAND = "#e74236"
MARKER_RADIUS = 15  # px in the published image, whatever the source resolution
IMAGE_PIXEL_TOLERANCE = 1.5  # mean |difference| per channel (0-255) accepted by --check (encoder builds differ)
# A blur box left out changes few pixels a lot: more than this share of pixels off by more than
# LOCAL_DIFFERENCE in any channel fails --check, whatever the mean.
LOCAL_DIFFERENCE = 40
LOCAL_SHARE = 0.0005
VIDEO_SIZE_TOLERANCE = 0.15
OUT_PATTERN = re.compile(
    r"^manual/public/(images|videos)/[a-z0-9][a-z0-9_-]*/[a-z0-9][a-z0-9_-]*/[0-9]{2}-[a-z0-9][a-z0-9-]*\.(webp|png|mp4)$")
KEYS = {"id", "deck", "deck_sha256", "slide", "media", "kind", "out", "width", "rotate", "crop", "blur", "markers",
        "alt", "trim", "tier", "notes"}
# Clockwise rotation applied right after decoding; crop, blur and markers then use the rotated pixels.
ROTATIONS = {0: None, 90: Image.Transpose.ROTATE_270, 180: Image.Transpose.ROTATE_180, 270: Image.Transpose.ROTATE_90}
REQUIRED = {"id", "deck", "deck_sha256", "slide", "media", "kind", "out", "alt", "tier"}
PILLOW_FORMATS = ["PNG", "JPEG", "GIF", "BMP", "WEBP", "TIFF"]
# Read only local files, only through these demuxers (the mov demuxer covers .mp4/.m4v/.mov).
FFMPEG_INPUT_GUARD = ["-protocol_whitelist", "file",
                      "-format_whitelist", "mov,mp4,m4a,3gp,3g2,mj2,avi,matroska,webm,asf,mpeg"]
DURATION = re.compile(rb"Duration: (\d+):(\d{2}):(\d{2}(?:\.\d+)?)")


def load_deck_media() -> ModuleType:
    """Load the sibling deck_media.py by path: ``python -I`` leaves the script folder off sys.path."""
    spec = importlib.util.spec_from_file_location("deck_media", Path(__file__).with_name("deck_media.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["deck_media"] = module
    spec.loader.exec_module(module)
    return module


dm = load_deck_media()


class AssetError(Exception):
    """An entry cannot be built as specified (bad input, size limit, missing deck)."""


@dataclass(frozen=True)
class Entry:
    id: str
    deck: str
    deck_sha256: str
    slide: int
    media: str
    kind: str
    out: str
    alt: str
    tier: str
    width: int | None = None
    rotate: int = 0
    crop: tuple[int, int, int, int] | None = None
    blur: tuple[tuple[int, int, int, int], ...] = ()
    markers: tuple[tuple[int, int, int], ...] = ()
    trim: tuple[float, float] | None = None
    notes: str = ""

    @property
    def poster(self) -> str:
        return re.sub(r"\.mp4$", ".poster.webp", self.out)

    def outputs(self) -> list[str]:
        return [self.out, self.poster] if self.kind == "video" else [self.out]


# ── Selection file ───────────────────────────────────────────────────────────────────────────────

def _box(value: Any, where: str) -> tuple[int, int, int, int]:
    if not (isinstance(value, list) and len(value) == 4 and all(isinstance(v, int) and v >= 0 for v in value)):
        raise AssetError(f"{where}: expected [x0, y0, x1, y1] with non-negative integers")
    x0, y0, x1, y1 = value
    if x1 <= x0 or y1 <= y0:
        raise AssetError(f"{where}: x1/y1 must be larger than x0/y0")
    return x0, y0, x1, y1


def _check_types(raw: dict, where: str) -> None:
    unknown, missing = set(raw) - KEYS, REQUIRED - set(raw)
    if unknown or missing:
        raise AssetError(f"{where}: unknown keys {sorted(unknown)}, missing keys {sorted(missing)}")
    for key in REQUIRED - {"slide"}:
        if not isinstance(raw[key], str) or not raw[key].strip():
            raise AssetError(f"{where}: {key} must be a non-empty string (quote it in YAML)")
    if not isinstance(raw["slide"], int) or raw["slide"] < 1:
        raise AssetError(f"{where}: slide must be a positive integer")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", raw["id"]):
        raise AssetError(f"{where}: id must be lower-case kebab-case")
    if not re.fullmatch(r"[0-9a-f]{64}", raw["deck_sha256"]):
        raise AssetError(f"{where}: deck_sha256 must be 64 lower-case hex digits")
    if "/" in raw["deck"] or "\\" in raw["deck"] or not raw["deck"].endswith((".pptx", ".pdf")):
        raise AssetError(f"{where}: deck must be a .pptx or .pdf file name without folders")
    if not re.fullmatch(r"[A-Za-z0-9._-]+", raw["media"]):
        raise AssetError(f"{where}: media must be a file name such as image12.png")
    if raw["kind"] not in SIZE_LIMIT or raw["tier"] not in ("U", "S"):
        raise AssetError(f"{where}: kind must be photo|screenshot|lineart|video and tier U|S")
    suffixes = input_suffixes(raw["kind"])
    if Path(raw["media"]).suffix.lower() not in suffixes:
        raise AssetError(f"{where}: a {raw['kind']} is built from {', '.join(sorted(suffixes))} media only")


def input_suffixes(kind: str) -> set[str]:
    """Media suffixes a kind may be built from (SVG is not rasterised: it can carry scripts)."""
    return dm.MEDIA_TYPES["video"] if kind == "video" else dm.MEDIA_TYPES["image"] - {".svg"}


def _check_out(raw: dict, where: str) -> None:
    out, kind = raw["out"], raw["kind"]
    if not OUT_PATTERN.match(out) or out.endswith(".poster.webp"):
        raise AssetError(f"{where}: out must match manual/public/images|videos/<section>/<page-stem>/NN-<what>.ext")
    expected = {"video": (".mp4",), "photo": (".webp",), "screenshot": (".png", ".webp"), "lineart": (".png", ".webp")}
    folder = "videos" if kind == "video" else "images"
    if not out.endswith(expected[kind]) or not out.startswith(f"manual/public/{folder}/"):
        raise AssetError(f"{where}: a {kind} goes to manual/public/{folder}/ as {'/'.join(expected[kind])}")


def _check_alt(alt: str, where: str) -> None:
    if len(alt.split()) < 4 or not alt.rstrip().endswith("."):
        raise AssetError(f"{where}: alt must be a full English sentence (4+ words, ending with a full stop)")


def parse_entry(raw: Any, index: int) -> Entry:
    where = f"selection.yml entry {index + 1}"
    if not isinstance(raw, dict):
        raise AssetError(f"{where}: expected a mapping")
    where = f"selection.yml entry {raw.get('id', index + 1)!s}"
    _check_types(raw, where)
    _check_out(raw, where)
    _check_alt(raw["alt"], where)
    width = raw.get("width")
    if width is not None and (not isinstance(width, int) or not 16 <= width <= MAX_WIDTH["photo"]):
        raise AssetError(f"{where}: width must be an integer from 16 to {MAX_WIDTH['photo']}")
    rotate = raw.get("rotate", 0)
    if rotate not in ROTATIONS or isinstance(rotate, bool):
        raise AssetError(f"{where}: rotate must be 0, 90, 180 or 270 (degrees clockwise)")
    markers = []
    for marker in raw.get("markers") or []:
        if not (isinstance(marker, dict) and set(marker) == {"n", "x", "y"}
                and all(isinstance(marker[k], int) and marker[k] >= 0 for k in marker)):
            raise AssetError(f"{where}: markers are {{n, x, y}} with non-negative integers")
        markers.append((marker["n"], marker["x"], marker["y"]))
    if len({n for n, _, _ in markers}) != len(markers):
        raise AssetError(f"{where}: marker numbers must be unique")
    trim = raw.get("trim")
    if trim is not None:
        if raw["kind"] != "video" or not (isinstance(trim, list) and len(trim) == 2
                                          and all(isinstance(t, (int, float)) for t in trim) and 0 <= trim[0] < trim[1]):
            raise AssetError(f"{where}: trim is [start, end] seconds, for videos only")
        if trim[1] - trim[0] > MAX_CLIP_SECONDS:
            raise AssetError(f"{where}: trim gives more than {MAX_CLIP_SECONDS:.0f} s")
    if raw["kind"] == "video" and (raw.get("crop") or raw.get("blur") or raw.get("markers") or rotate):
        raise AssetError(f"{where}: rotate, crop, blur and markers are for images only")
    return Entry(
        id=raw["id"], deck=raw["deck"], deck_sha256=raw["deck_sha256"], slide=raw["slide"], media=raw["media"],
        kind=raw["kind"], out=raw["out"], alt=raw["alt"].strip(), tier=raw["tier"], width=width, rotate=rotate,
        crop=_box(raw["crop"], f"{where}: crop") if raw.get("crop") is not None else None,
        blur=tuple(_box(box, f"{where}: blur") for box in raw.get("blur") or []),
        markers=tuple(markers), trim=(float(trim[0]), float(trim[1])) if trim else None,
        notes=str(raw.get("notes") or ""))


def load_selection(path: Path) -> list[Entry]:
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    if raw is None:
        raw = []
    if not isinstance(raw, list):
        raise AssetError(f"{path}: the top level must be a list")
    entries = [parse_entry(item, index) for index, item in enumerate(raw)]
    for attribute in ("id", "out"):
        seen: set[str] = set()
        for entry in entries:
            value = getattr(entry, attribute)
            if value in seen:
                raise AssetError(f"{path}: duplicate {attribute} {value!r}")
            seen.add(value)
    return entries


# ── Source decks ─────────────────────────────────────────────────────────────────────────────────

class DeckIndex:
    """Finds a deck by file name under the source root and checks its SHA256."""

    def __init__(self, root: Path) -> None:
        self.paths: dict[str, list[Path]] = {}
        for path in sorted(root.rglob("*")):
            if path.suffix.lower() in (".pptx", ".pdf") and path.is_file():
                self.paths.setdefault(path.name, []).append(path)
        self.hashes: dict[Path, str] = {}

    def find(self, name: str, sha256: str) -> Path:
        candidates = self.paths.get(name, [])
        for path in candidates:
            if self.hashes.setdefault(path, dm.sha256_file(path)) == sha256:
                return path
        if candidates:
            found = ", ".join(f"{path} ({self.hashes[path][:12]}…)" for path in candidates)
            raise AssetError(f"{name}: SHA256 differs from selection.yml ({sha256[:12]}…): {found}")
        raise AssetError(f"{name}: not found under the source root")


def read_media(deck_path: Path, entry: Entry, pdf_dpi: int) -> bytes:
    """Bytes of the selected media, read from the deck in memory (PDF pages are rendered)."""
    if deck_path.suffix.lower() == ".pdf":
        return render_pdf_page(deck_path, entry, pdf_dpi)
    budget = dm.ByteBudget(1024 * KB * KB)
    with dm.open_deck(deck_path) as deck:
        media = dm.find_slide_media(deck, entry.slide, entry.media, budget)
        return budget.read(deck, media.member)


def render_pdf_page(deck_path: Path, entry: Entry, dpi: int) -> bytes:
    match = re.fullmatch(r"page(\d+)\.png", entry.media)
    pdftoppm = shutil.which("pdftoppm")
    if not match or int(match.group(1)) != entry.slide:
        raise AssetError(f"{entry.id}: for a PDF, media must be page<slide>.png")
    if not pdftoppm:
        raise AssetError(f"{entry.id}: pdftoppm (poppler-utils) is needed to render PDF pages")
    if dm.check_pdf_pages(deck_path, entry.slide, entry.slide, dpi) != 1:
        raise AssetError(f"{entry.id}: {entry.deck} has no page {entry.slide}")
    page = str(entry.slide)
    with tempfile.TemporaryDirectory() as work:
        subprocess.run([pdftoppm, "-r", str(dpi), "-f", page, "-l", page, "-png", "-singlefile",
                        str(deck_path.resolve()), str(Path(work) / "page")], check=True, timeout=dm.PDF_TIMEOUT)
        return (Path(work) / "page.png").read_bytes()


# ── Images ───────────────────────────────────────────────────────────────────────────────────────

def decode_image(data: bytes, entry: Entry) -> Image.Image:
    try:
        # Pillow picks the decoder from the content, not the name: allow only plain raster formats.
        image = Image.open(io.BytesIO(data), formats=PILLOW_FORMATS)
        image.load()
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise AssetError(f"{entry.id}: cannot decode {entry.media} as {'/'.join(PILLOW_FORMATS)} ({error}); "
                         "export it as PNG/JPEG first") from error
    image = ImageOps.exif_transpose(image)
    if ROTATIONS[entry.rotate] is not None:
        image = image.transpose(ROTATIONS[entry.rotate])
    icc = image.info.get("icc_profile")
    if icc:
        try:  # keep the colours when the photo is not sRGB; the profile itself is not published
            source = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            target_mode = "RGBA" if "A" in image.getbands() else "RGB"
            image = ImageCms.profileToProfile(image.convert(target_mode), source, ImageCms.createProfile("sRGB"),
                                              outputMode=target_mode)
        except (ImageCms.PyCMSError, OSError, ValueError):
            pass
    has_alpha = "A" in image.getbands() or "transparency" in image.info
    return image.convert("RGBA" if has_alpha else "RGB")


def output_scale(entry: Entry, crop_width: int) -> float:
    target = min(entry.width or MAX_WIDTH[entry.kind], MAX_WIDTH[entry.kind], crop_width)
    return target / crop_width


def blur_regions(image: Image.Image, boxes: list[tuple[int, int, int, int]]) -> Image.Image:
    for box in boxes:
        region = image.crop(box)
        # Strong enough that faces and serial labels cannot be read back, also after resizing.
        radius = max(12, max(region.size) // 4)
        image.paste(region.filter(ImageFilter.GaussianBlur(radius)), box[:2])
    return image


def draw_markers(image: Image.Image, markers: list[tuple[int, int, int]], scale: float) -> Image.Image:
    radius = round(MARKER_RADIUS / scale)
    outline = max(1, round(2 / scale))
    font = ImageFont.load_default(size=max(8, round(radius * 1.2)))
    draw = ImageDraw.Draw(image)
    for number, x, y in markers:
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=BRAND, outline="white", width=outline)
        draw.text((x, y), str(number), fill="white", font=font, anchor="mm")
    return image


def blur_boxes_in_crop(entry: Entry, source_size: tuple[int, int],
                       crop: tuple[int, int, int, int]) -> list[tuple[int, int, int, int]]:
    """Blur boxes moved into the cropped image. A box outside the source or the crop is an error, not
    a silent no-op: it usually means coordinates relative to the crop, and the region would be published."""
    width, height = source_size
    ox, oy, cx1, cy1 = crop
    boxes = []
    for box in entry.blur:
        x0, y0, x1, y1 = box
        if x1 > width or y1 > height:
            raise AssetError(f"{entry.id}: blur {list(box)} is outside the {width}x{height} source image")
        clipped = (max(x0, ox), max(y0, oy), min(x1, cx1), min(y1, cy1))
        if clipped[2] <= clipped[0] or clipped[3] <= clipped[1]:
            raise AssetError(f"{entry.id}: blur {list(box)} does not overlap crop {list(crop)}; "
                             "blur coordinates are source pixels, not crop pixels")
        if clipped != box:
            print(f"[assets] {entry.id}: blur {list(box)} is clipped to the crop as {list(clipped)}")
        boxes.append((clipped[0] - ox, clipped[1] - oy, clipped[2] - ox, clipped[3] - oy))
    return boxes


def edit_image(image: Image.Image, entry: Entry) -> Image.Image:
    """crop -> blur -> markers -> resize, with all coordinates in source pixels."""
    crop = entry.crop or (0, 0, *image.size)
    if crop[2] > image.width or crop[3] > image.height:
        raise AssetError(f"{entry.id}: crop {crop} is outside the {image.width}x{image.height} image")
    ox, oy = crop[:2]
    boxes = blur_boxes_in_crop(entry, image.size, crop)
    image = blur_regions(image.crop(crop), boxes)
    scale = output_scale(entry, image.width)
    markers = [(n, x - ox, y - oy) for n, x, y in entry.markers]
    outside = [n for n, x, y in markers if not (0 <= x < image.width and 0 <= y < image.height)]
    if outside:
        raise AssetError(f"{entry.id}: markers {outside} are outside the cropped image")
    image = draw_markers(image, markers, scale)
    if scale < 1:
        size = (round(image.width * scale), max(1, round(image.height * scale)))
        image = image.resize(size, Image.Resampling.LANCZOS)
    return image


def clean_copy(image: Image.Image) -> Image.Image:
    """Same pixels without any metadata (EXIF, XMP, ICC, text chunks)."""
    clean = image.copy()
    clean.info = {key: value for key, value in image.info.items() if key == "transparency"}
    return clean


def encode_webp(image: Image.Image, **options: Any) -> bytes:
    buffer = io.BytesIO()
    clean_copy(image).save(buffer, "WEBP", method=6, **options)
    return buffer.getvalue()


def encode_png(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    clean_copy(image).save(buffer, "PNG", optimize=True)
    return buffer.getvalue()


def encode_photo(image: Image.Image, limit: int, label: str) -> bytes:
    if image.mode == "RGBA":  # photos have no transparency on the site's white pages
        background = Image.new("RGB", image.size, "white")
        background.paste(image, mask=image.getchannel("A"))
        image = background
    for quality in PHOTO_QUALITIES:
        data = encode_webp(image, quality=quality)
        if len(data) <= limit:
            return data
    raise AssetError(f"{label}: {len(data) // KB} KB at WebP q{PHOTO_QUALITIES[-1]}, above {limit // KB} KB; "
                     "crop tighter or lower width")


def quantize(image: Image.Image, colours: int) -> Image.Image:
    method = Image.Quantize.FASTOCTREE if image.mode == "RGBA" else Image.Quantize.MEDIANCUT
    return image.quantize(colours, method=method, dither=Image.Dither.FLOYDSTEINBERG)


def encode_graphic(image: Image.Image, out: str, limit: int, label: str) -> bytes:
    """8-bit PNG or lossless WebP of the quantized image, per the out extension."""
    as_webp = out.endswith(".webp")
    for colours in PALETTE_COLOURS:
        palette = quantize(image, colours)
        png = encode_png(palette)
        webp = encode_webp(palette.convert(image.mode), lossless=True, quality=100)
        data, other = (webp, png) if as_webp else (png, webp)
        if len(other) < 0.85 * len(data):
            print(f"[assets] {label}: {'PNG' if as_webp else 'lossless WebP'} would be {len(other) // KB} KB "
                  f"instead of {len(data) // KB} KB; consider changing the out extension")
        if len(data) <= limit:
            return data
    raise AssetError(f"{label}: {len(data) // KB} KB with {PALETTE_COLOURS[-1]} colours, above {limit // KB} KB")


def build_image(data: bytes, entry: Entry) -> dict[str, bytes]:
    image = edit_image(decode_image(data, entry), entry)
    limit = SIZE_LIMIT[entry.kind]
    if entry.kind == "photo":
        return {entry.out: encode_photo(image, limit, entry.id)}
    return {entry.out: encode_graphic(image, entry.out, limit, entry.id)}


# ── Video ────────────────────────────────────────────────────────────────────────────────────────

def ffmpeg_exe() -> str:
    import imageio_ffmpeg  # only clips need the bundled ffmpeg (a large download)

    return imageio_ffmpeg.get_ffmpeg_exe()


def clip_seconds(path: Path) -> float:
    import imageio_ffmpeg

    return imageio_ffmpeg.count_frames_and_secs(str(path))[1]


def source_seconds(ffmpeg: str, source: Path) -> float | None:
    """Duration from the container header (None when it has none), read before any encoding."""
    result = subprocess.run([ffmpeg, "-hide_banner", "-nostdin", *FFMPEG_INPUT_GUARD, "-i", str(source)],
                            capture_output=True, timeout=120, check=False)  # exits 1: no output given
    match = DURATION.search(result.stderr)
    if not match:
        if b"Invalid data" in result.stderr or b"not on whitelist" in result.stderr:
            message = result.stderr.decode("utf-8", "replace").strip().splitlines()[-1]
            raise AssetError(f"ffmpeg cannot read the clip: {message}")
        return None
    hours, minutes, seconds = match.groups()
    return int(hours) * 3600 + int(minutes) * 60 + float(seconds)


def check_clip_length(entry: Entry, seconds: float | None) -> float:
    """Length to encode; fails at once when the result would be too long (encoding is slow)."""
    if seconds is not None and entry.trim and entry.trim[0] >= seconds:
        raise AssetError(f"{entry.id}: trim starts at {entry.trim[0]} s, the clip is {seconds:.1f} s")
    if entry.trim:
        return entry.trim[1] - entry.trim[0]
    if seconds is not None and seconds > MAX_CLIP_SECONDS + 0.5:
        raise AssetError(f"{entry.id}: clip is {seconds:.1f} s; trim it to {MAX_CLIP_SECONDS:.0f} s or less")
    return MAX_CLIP_SECONDS + 1.0  # no duration in the header: cap the encode, the result is checked after


def encode_clip(ffmpeg: str, source: Path, target: Path, entry: Entry, crf: int, length: float) -> None:
    width = min(entry.width or MAX_WIDTH["video"], MAX_WIDTH["video"])
    scale = (f"scale=w='min({width},iw)':h='min({MAX_VIDEO_HEIGHT},ih)':force_original_aspect_ratio=decrease"
             ":force_divisible_by=2:flags=lanczos,setsar=1,format=yuv420p")
    trim_in = ["-ss", f"{entry.trim[0]:.3f}"] if entry.trim else []
    command = [ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", "-y", *FFMPEG_INPUT_GUARD, *trim_in,
               "-i", str(source), "-t", f"{length:.3f}", "-map", "0:v:0", "-an", "-sn", "-dn",
               "-map_metadata", "-1", "-map_chapters", "-1", "-vf", scale, "-fpsmax", str(MAX_FPS), "-c:v", "libx264", "-preset", "slow", "-crf", str(crf),
               "-profile:v", "high", "-pix_fmt", "yuv420p", "-threads", "1", "-movflags", "+faststart",
               "-fflags", "+bitexact", "-flags:v", "+bitexact", str(target)]
    subprocess.run(command, check=True, timeout=1800)


def poster_frame(ffmpeg: str, clip: Path) -> Image.Image:
    command = [ffmpeg, "-hide_banner", "-nostdin", "-loglevel", "error", *FFMPEG_INPUT_GUARD, "-i", str(clip),
               "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"]
    result = subprocess.run(command, check=True, capture_output=True, timeout=300)
    return Image.open(io.BytesIO(result.stdout), formats=["PNG"]).convert("RGB")


def build_video(data: bytes, entry: Entry) -> dict[str, bytes]:
    ffmpeg = ffmpeg_exe()
    limit = SIZE_LIMIT["video"]
    with tempfile.TemporaryDirectory() as work:
        source, target = Path(work) / f"source{Path(entry.media).suffix}", Path(work) / "clip.mp4"
        source.write_bytes(data)  # ffmpeg needs a seekable file: the MP4 index may sit at the end
        length = check_clip_length(entry, source_seconds(ffmpeg, source))
        for crf in VIDEO_CRFS:
            encode_clip(ffmpeg, source, target, entry, crf, length)
            if target.stat().st_size <= limit:
                break
        else:
            raise AssetError(f"{entry.id}: {target.stat().st_size // KB} KB at CRF {VIDEO_CRFS[-1]}, "
                             f"above {limit // KB} KB; trim it shorter")
        seconds = clip_seconds(target)
        if seconds > MAX_CLIP_SECONDS + 0.5:
            raise AssetError(f"{entry.id}: clip is {seconds:.1f} s; trim it to {MAX_CLIP_SECONDS:.0f} s or less")
        poster = encode_photo(poster_frame(ffmpeg, target), SIZE_LIMIT["photo"], f"{entry.id} poster")
        return {entry.out: target.read_bytes(), entry.poster: poster}


def build_entry(entry: Entry, decks: DeckIndex, pdf_dpi: int) -> dict[str, bytes]:
    data = read_media(decks.find(entry.deck, entry.deck_sha256), entry, pdf_dpi)
    return build_video(data, entry) if entry.kind == "video" else build_image(data, entry)


# ── Compare (--check) ────────────────────────────────────────────────────────────────────────────

def same_image(committed: Path, rebuilt: bytes) -> str | None:
    with Image.open(committed) as old_file, Image.open(io.BytesIO(rebuilt)) as new_file:
        old, new = old_file.convert("RGBA"), new_file.convert("RGBA")
    if old.size != new.size:
        return f"size {old.size} != rebuilt {new.size}"
    difference = ImageChops.difference(old, new)
    mean = sum(ImageStat.Stat(difference).mean) / 4
    if mean > IMAGE_PIXEL_TOLERANCE:
        return f"pixels differ (mean {mean:.2f} per channel)"
    # Largest channel difference per pixel, thresholded: a local edit (blur box, marker) shows here.
    channels = [band.point(lambda value: 255 if value > LOCAL_DIFFERENCE else 0) for band in difference.split()]
    changed = channels[0]
    for band in channels[1:]:
        changed = ImageChops.lighter(changed, band)
    share = changed.histogram()[255] / (old.width * old.height)
    if share > LOCAL_SHARE:
        return f"{share:.2%} of the pixels differ by more than {LOCAL_DIFFERENCE} (box {changed.getbbox()})"
    return None


def compare_output(path: Path, rebuilt: bytes) -> str | None:
    if not path.exists():
        return "missing"
    if path.suffix == ".mp4":
        size = path.stat().st_size
        ratio = abs(size - len(rebuilt)) / max(1, len(rebuilt))
        return None if ratio <= VIDEO_SIZE_TOLERANCE else f"{size} bytes, rebuilt {len(rebuilt)} bytes"
    return same_image(path, rebuilt)


# ── Driver ───────────────────────────────────────────────────────────────────────────────────────

def source_root(cli_value: Path | None) -> Path | None:
    value = cli_value or (Path(os.environ["RBY1_DOCS_SRC"]) if os.environ.get("RBY1_DOCS_SRC") else None)
    if value is not None and not value.expanduser().is_dir():
        raise SystemExit(f"source root {value} is not a folder")
    return value.expanduser().resolve() if value else None


def write_outputs(outputs: dict[str, bytes], repo: Path) -> None:
    for relative, data in outputs.items():
        path = repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists() or path.read_bytes() != data:
            path.write_bytes(data)
        print(f"[assets] wrote {relative} ({len(data) // KB} KB)")


def run(entries: list[Entry], src: Path | None, args: argparse.Namespace) -> list[str]:
    errors: list[str] = []
    if src is None:
        if not args.check:
            raise SystemExit("no source decks: pass --src or set RBY1_DOCS_SRC")
        for entry in entries:
            errors += [f"{entry.id}: {out} is missing" for out in entry.outputs() if not (args.repo / out).is_file()]
        print(f"[assets] {len(entries)} entries; decks not available, checked that the outputs exist")
        return errors
    decks = DeckIndex(src)
    for entry in entries:
        try:
            outputs = build_entry(entry, decks, args.pdf_dpi)
        except (AssetError, dm.DeckError, subprocess.SubprocessError, OSError) as error:
            errors.append(f"{entry.id}: {error}")
            continue
        if args.check:
            errors += [f"{entry.id}: {out}: {problem}" for out, data in outputs.items()
                       if (problem := compare_output(args.repo / out, data))]
        else:
            write_outputs(outputs, args.repo)
    print(f"[assets] {len(entries)} entries {'checked' if args.check else 'built'}, {len(errors)} errors")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--selection", type=Path, default=SELECTION, help="selection file (default doc/assets/selection.yml)")
    parser.add_argument("--src", type=Path, help="folder holding the source decks (default: $RBY1_DOCS_SRC)")
    parser.add_argument("--repo", type=Path, default=ROOT, help="repository root the out paths are relative to")
    parser.add_argument("--only", nargs="+", metavar="ID", help="build only these entries")
    parser.add_argument("--check", action="store_true", help="compare with the committed outputs instead of writing")
    parser.add_argument("--pdf-dpi", type=int, default=100, help="PDF page resolution; keep it equal to extract_deck_media.py")
    args = parser.parse_args()

    try:
        entries = load_selection(args.selection)
    except (AssetError, yaml.YAMLError) as error:
        print(f"[assets] {error}")
        return 1
    if args.only:
        unknown = set(args.only) - {entry.id for entry in entries}
        if unknown:
            raise SystemExit(f"unknown ids: {sorted(unknown)}")
        entries = [entry for entry in entries if entry.id in args.only]
    errors = run(entries, source_root(args.src), args)
    for error in errors:
        print(f"  {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
