"""Cut InterVariable.woff2 into Unicode-range subsets."""

import json
import unicodedata
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.unicodedata import block

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src/InterVariable.woff2"
FONTS = ROOT / "vendor/assets/fonts"

# Superscripts and subscripts sit with Latin to keep kerning in text like H₂O.
LATIN_BLOCKS = {"Superscripts and Subscripts"}
# Characters outside Google's ranges, split so a page using arrows does not
# also download every other symbol.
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

google_ranges = json.loads(Path(__file__).with_name("inter-unicode.json").read_text())
# Browsers prefer the last matching face when ranges overlap.
latin_range = google_ranges.pop("latin")
google_ranges["latin"] = latin_range

subsets = {}
remaining = cmap.copy()
for name, ranges in google_ranges.items():
    points = parse(ranges) & cmap
    added = {p for p in cmap if block(chr(p)) in LATIN_BLOCKS} if name == "latin" else set()
    if added:
        points, ranges = points | added, format_ranges(parse(ranges) | added)
    subsets[name] = (points, ranges)
    remaining -= points

# A separate subset for leftover marks would lose their positioning with base letters.
# Private-use glyphs are reached through font features.
remaining = {
    p for p in remaining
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
