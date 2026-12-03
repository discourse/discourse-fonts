"""Cut InterVariable.woff2 into Unicode-range subsets, keeping every OpenType feature."""

import json
import unicodedata
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

FONTS = Path(__file__).resolve().parents[1] / "vendor/assets/fonts"
SOURCE = FONTS / "InterVariable.woff2"

# The ranges Google Fonts serves for Inter. They overlap and browsers prefer the
# last matching face, so latin stays last.
GOOGLE_RANGES = {
    "cyrillic-ext": "U+0460-052F,U+1C80-1C8A,U+20B4,U+2DE0-2DFF,U+A640-A69F,U+FE2E-FE2F",
    "cyrillic": "U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116",
    "greek-ext": "U+1F00-1FFF",
    "greek": "U+0370-0377,U+037A-037F,U+0384-038A,U+038C,U+038E-03A1,U+03A3-03FF",
    "vietnamese": "U+0102-0103,U+0110-0111,U+0128-0129,U+0168-0169,U+01A0-01A1,U+01AF-01B0,U+0300-0301,U+0303-0304,U+0308-0309,U+0323,U+0329,U+1EA0-1EF9,U+20AB",
    "latin-ext": "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF",
    "latin": "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD",
}
# Google's Latin files also carry these marks so accented letters can be built.
SHARED_MARKS = {"latin": {0x300, 0x301, 0x303, 0x309, 0x323}, "latin-ext": {0x300, 0x301, 0x303, 0x309, 0x323}}
# Superscripts and subscripts sit with Latin to keep kerning in text like H₂O.
LATIN_ADDITIONS = {"latin": [(0x2070, 0x209F)]}
# Characters Inter has outside Google's ranges, split so a page using arrows
# does not also download every other symbol.
EXTRA_BLOCKS = {
    "arrows": [(0x2190, 0x21FF)],
    "symbols": [(0x2460, 0x24FF), (0x25A0, 0x25FF), (0x2600, 0x26FF), (0x2700, 0x27BF), (0x27F0, 0x27FF)],
}


def parse(ranges):
    points = set()
    for part in ranges.split(","):
        first, _, last = part.removeprefix("U+").partition("-")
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

def in_blocks(point, blocks):
    return any(first <= point <= last for first, last in blocks)


additions = {name: {p for p in cmap if in_blocks(p, blocks)} for name, blocks in LATIN_ADDITIONS.items()}
covered = set().union(*(parse(r) for r in GOOGLE_RANGES.values()), *additions.values())
remaining = {
    p for p in cmap - covered
    if not 0xE000 <= p <= 0xF8FF and not unicodedata.category(chr(p)).startswith("M")
}
subsets = {}
for name, blocks in EXTRA_BLOCKS.items():
    points = {p for p in remaining if in_blocks(p, blocks)}
    remaining -= points
    subsets[name] = (points, format_ranges(points))
subsets["rest"] = (remaining, format_ranges(remaining))
for name, ranges in GOOGLE_RANGES.items():
    added = additions.get(name, set())
    subsets[name] = ((parse(ranges) & cmap) | added, ranges + ("," + format_ranges(added) if added else ""))

manifest = {}
for name, (points, ranges) in subsets.items():
    output = FONTS / f"InterVariable-{name}.woff2"
    unicodes = sorted(points | SHARED_MARKS.get(name, set()))
    subset.main([
        str(SOURCE),
        "--unicodes=" + ",".join(f"U+{p:04X}" for p in unicodes),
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
