"""Cut InterVariable.woff2 into Unicode-range subsets.

The script ranges are the ones Google Fonts serves for Inter, read from the
pinned Fontsource package on npm.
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

FONTSOURCE_TARBALL = "https://registry.npmjs.org/@fontsource-variable/inter/-/inter-5.3.0.tgz"
FONTSOURCE_INTEGRITY = "sha512-OupL48va4JNofb97w6NYeF9S7W/kHNKM0Er8Dem5nqi4jeOLrVJDoE8tZEpnMJmtkvNbB1EIPPwHcdkF6b1oUA=="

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


def google_ranges():
    with urllib.request.urlopen(FONTSOURCE_TARBALL, timeout=60) as response:
        tarball = response.read()
    digest = base64.b64encode(hashlib.sha512(tarball).digest()).decode()
    if f"sha512-{digest}" != FONTSOURCE_INTEGRITY:
        raise ValueError(f"{FONTSOURCE_TARBALL} does not match FONTSOURCE_INTEGRITY")
    with tarfile.open(fileobj=io.BytesIO(tarball)) as archive:
        return json.load(archive.extractfile("package/unicode.json"))


def parse(ranges):
    points = set()
    for part in ranges.split(","):
        first, _, last = part.strip().removeprefix("U+").partition("-")
        points.update(range(int(first, 16), int(last or first, 16) + 1))
    return points


def format_ranges(points):
    runs = []
    for point in sorted(points):
        if runs and point == runs[-1][1] + 1:
            runs[-1][1] = point
        else:
            runs.append([point, point])
    return ",".join(f"U+{first:04X}" if first == last else f"U+{first:04X}-{last:04X}" for first, last in runs)


def axes(font):
    return [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]


with TTFont(SOURCE) as font:
    cmap = set(font.getBestCmap())
    source_axes = axes(font)

# Google's ranges overlap and browsers prefer the last matching face, so they
# keep their order, latin last.
subsets = {}
for name, ranges in google_ranges().items():
    points = parse(ranges) & cmap
    added = {p for p in cmap if block(chr(p)) in LATIN_BLOCKS} if name == "latin" else set()
    if added:
        points, ranges = points | added, format_ranges(parse(ranges) | added)
    subsets[name] = (points, ranges)

covered = set().union(*(parse(ranges) | points for points, ranges in subsets.values()))
# A combining mark only renders with its base letter's face, so a separate file
# could not serve it. Private-use glyphs are only reached through features.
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

manifest_path = FONTS / "InterVariable-subsets.json"
previous = json.loads(manifest_path.read_text())["subsets"] if manifest_path.exists() else []
for name in {entry["name"] for entry in previous} - subsets.keys():
    (FONTS / f"InterVariable-{name}.woff2").unlink(missing_ok=True)

for name, (points, ranges) in subsets.items():
    if not points <= parse(ranges):
        raise ValueError(f"{name} has characters outside its unicode-range")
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

manifest = {"subsets": [{"name": name, "range": ranges} for name, (_, ranges) in subsets.items()]}
manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
