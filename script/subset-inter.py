"""Cut InterVariable.woff2 into Unicode-range subsets, keeping every OpenType feature.

The script ranges, and the extra characters Google adds to each file, are read
from the Google Fonts build of Inter that Fontsource publishes on npm.
"""

import base64
import hashlib
import io
import json
import tarfile
import unicodedata
import urllib.request
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.unicodedata import block

FONTSOURCE_PACKAGE = "@fontsource-variable/inter"
FONTSOURCE_VERSION = "5.3.0"

FONTS = Path(__file__).resolve().parents[1] / "vendor/assets/fonts"
SOURCE = FONTS / "InterVariable.woff2"

# Superscripts and subscripts sit with Latin to keep kerning in text like H₂O.
LATIN_ADDITIONS = {"latin": {"Superscripts and Subscripts"}}
# Characters Inter has outside Google's ranges, split so a page using arrows
# does not also download every other symbol.
EXTRA_BLOCKS = {
    "arrows": {"Arrows"},
    "symbols": {
        "Dingbats",
        "Enclosed Alphanumerics",
        "Geometric Shapes",
        "Miscellaneous Symbols",
        "Supplemental Arrows-A",
    },
}


def fetch(url):
    with urllib.request.urlopen(url) as response:
        return response.read()


def fontsource_files():
    name = f"{FONTSOURCE_PACKAGE}/{FONTSOURCE_VERSION}"
    dist = json.loads(fetch(f"https://registry.npmjs.org/{name}"))["dist"]
    tarball = fetch(dist["tarball"])
    digest = base64.b64encode(hashlib.sha512(tarball).digest()).decode()
    if dist["integrity"] != f"sha512-{digest}":
        raise ValueError(f"{name} does not match its registry checksum")
    with tarfile.open(fileobj=io.BytesIO(tarball)) as archive:
        return {
            member.name.removeprefix("package/"): archive.extractfile(member).read()
            for member in archive.getmembers()
            if member.isfile()
        }


def parse(ranges):
    points = set()
    for part in ranges.split(","):
        first, _, last = part.strip().removeprefix("U+").partition("-")
        points.update(range(int(first, 16), int(last or first, 16) + 1))
    return points


def format_ranges(points):
    runs, ordered = [], sorted(points)
    start = previous = ordered[0]
    for point in ordered[1:] + [None]:
        if point != (previous + 1 if point is not None else None):
            runs.append(f"U+{start:04X}" if start == previous else f"U+{start:04X}-{previous:04X}")
            start = point
        previous = point
    return ",".join(runs)


def font_version(font):
    return font["head"].fontRevision


def axes(font):
    return [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]


with TTFont(SOURCE) as font:
    cmap = set(font.getBestCmap())
    source_axes = axes(font)
    source_version = font_version(font)

files = fontsource_files()
# Google's ranges overlap and browsers prefer the last matching face, so the
# package's order, with latin last, is kept.
google_ranges = json.loads(files["unicode.json"])
subsets = {}
for name, ranges in google_ranges.items():
    with TTFont(io.BytesIO(files[f"files/inter-{name}-standard-normal.woff2"])) as google:
        if round(font_version(google), 3) != round(source_version, 3):
            raise ValueError(f"{FONTSOURCE_PACKAGE}@{FONTSOURCE_VERSION} is built from a different Inter release")
        advertised = parse(ranges)
        # Google also puts a few characters outside the range in each file.
        carried = set(google.getBestCmap()) - advertised
    added = {p for p in cmap if block(chr(p)) in LATIN_ADDITIONS.get(name, set())}
    subsets[name] = ((advertised & cmap) | added, carried & cmap, ranges + ("," + format_ranges(added) if added else ""))

covered = set().union(*(points | parse(ranges) for points, _, ranges in subsets.values()))
remaining = {
    p for p in cmap - covered
    if not 0xE000 <= p <= 0xF8FF and not unicodedata.category(chr(p)).startswith("M")
}
extras = {}
for name, blocks in EXTRA_BLOCKS.items():
    points = {p for p in remaining if block(chr(p)) in blocks}
    remaining -= points
    extras[name] = (points, set(), format_ranges(points))
extras["rest"] = (remaining, set(), format_ranges(remaining))

manifest = {}
for name, (points, carried, ranges) in {**extras, **subsets}.items():
    output = FONTS / f"InterVariable-{name}.woff2"
    subset.main([
        str(SOURCE),
        "--unicodes=" + ",".join(f"U+{p:04X}" for p in sorted(points | carried)),
        "--layout-features=*",
        "--name-IDs=*",
        "--flavor=woff2",
        f"--output-file={output}",
    ])
    with TTFont(output) as built:
        if not points <= set(built.getBestCmap()):
            raise ValueError(f"{name} is missing characters from the source")
        if axes(built) != source_axes:
            raise ValueError(f"{name} has different variation axes from the source")
    manifest[name] = ranges

(FONTS / "InterVariable-subsets.json").write_text(json.dumps({"subsets": manifest}, indent=2) + "\n")
