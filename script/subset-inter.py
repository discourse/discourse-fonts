"""Cut InterVariable.woff2 into Unicode-range subsets, keeping every OpenType feature.

The script ranges are the ones Google Fonts serves for Inter, read from the
Fontsource package on npm.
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

FONTSOURCE_PACKAGE = "@fontsource-variable/inter@5.3.0"

FONTS = Path(__file__).resolve().parents[1] / "vendor/assets/fonts"
SOURCE = FONTS / "InterVariable.woff2"

# Superscripts and subscripts sit with Latin to keep kerning in text like H₂O.
LATIN_BLOCKS = {"Superscripts and Subscripts"}
# Characters outside Google's ranges, split so a page using arrows does not
# also download every other symbol. Anything else goes to "rest".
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


def google_ranges():
    name, _, version = FONTSOURCE_PACKAGE.rpartition("@")
    dist = json.loads(fetch(f"https://registry.npmjs.org/{name}/{version}"))["dist"]
    tarball = fetch(dist["tarball"])
    digest = base64.b64encode(hashlib.sha512(tarball).digest()).decode()
    if dist["integrity"] != f"sha512-{digest}":
        raise ValueError(f"{FONTSOURCE_PACKAGE} does not match its registry checksum")
    with tarfile.open(fileobj=io.BytesIO(tarball)) as archive:
        return json.load(archive.extractfile("package/unicode.json"))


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


def axes(font):
    return [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]


with TTFont(SOURCE) as font:
    cmap = set(font.getBestCmap())
    source_axes = axes(font)

# name -> (characters to keep, unicode-range). Google's ranges overlap and
# browsers prefer the last matching face, so they keep their order, latin last.
subsets = {}
for name, ranges in google_ranges().items():
    points = parse(ranges) & cmap
    added = {p for p in cmap if block(chr(p)) in LATIN_BLOCKS} if name == "latin" else set()
    if added:
        points, ranges = points | added, f"{ranges},{format_ranges(added)}"
    subsets[name] = (points, ranges)

covered = set().union(*(parse(ranges) | points for points, ranges in subsets.values()))
remaining = {
    p for p in cmap - covered
    if not 0xE000 <= p <= 0xF8FF and not unicodedata.category(chr(p)).startswith("M")
}
extras = {}
for name, blocks in EXTRA_BLOCKS.items():
    points = {p for p in remaining if block(chr(p)) in blocks}
    remaining -= points
    extras[name] = points
extras["rest"] = remaining
subsets = {**{n: (p, format_ranges(p)) for n, p in extras.items() if p}, **subsets}

for stale in FONTS.glob("InterVariable-*.woff2"):
    if stale.stem.removeprefix("InterVariable-") not in subsets:
        stale.unlink()

for name, (points, _) in subsets.items():
    output = FONTS / f"InterVariable-{name}.woff2"
    subset.main([
        str(SOURCE),
        "--unicodes=" + ",".join(f"U+{p:04X}" for p in sorted(points)),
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

manifest = {"subsets": {name: ranges for name, (_, ranges) in subsets.items()}}
(FONTS / "InterVariable-subsets.json").write_text(json.dumps(manifest, indent=2) + "\n")
