"""Rebuild the Inter web fonts and their Unicode ranges using the pinned build tools."""

import json
from itertools import groupby
from pathlib import Path

from gfsubsets import CodepointsInSubset

from fontTools import subset, unicodedata
from fontTools.ttLib import TTFont

fonts = Path(__file__).resolve().parents[1] / "vendor/assets/fonts"
source = fonts / "InterVariable.woff2"
# Vietnamese claims shared Latin Extended letters before the larger latin-ext file.
subsets = (
    ("Latin", "latin"),
    ("Vietnamese", "vietnamese"),
    ("LatinExt", "latin-ext"),
    ("Greek", "greek"),
    ("GreekExt", "greek-ext"),
    ("Cyrillic", "cyrillic"),
    ("CyrillicExt", "cyrillic-ext"),
    ("Extended", None),
)


def axes(font):
    return [(a.axisTag, a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes]


def unicode_ranges(points):
    ranges = []
    for _, entries in groupby(enumerate(sorted(points)), lambda item: item[1] - item[0]):
        run = [point for _, point in entries]
        ranges.append(f"U+{run[0]:X}" if len(run) == 1 else f"U+{run[0]:X}-{run[-1]:X}")
    return ",".join(ranges)


with TTFont(source) as font:
    remaining = set(font.getBestCmap())
    source_axes = axes(font)

manifest = {}
for name, group in subsets:
    codepoints = remaining.copy()
    if group:
        codepoints.intersection_update(CodepointsInSubset(group, unique_glyphs=True))
    if group == "latin":
        # Navigation arrows commonly appear alongside Latin UI text.
        codepoints.update(cp for cp in remaining if unicodedata.block(chr(cp)) == "Arrows")
    if not codepoints:
        raise ValueError(f"No source characters assigned to {name}")
    # Keep combining marks for shaping clusters even when another face also has them.
    glyphs = codepoints | {0x20} | set(range(0x300, 0x370))
    remaining -= codepoints
    subset.main([
        str(source),
        "--unicodes=" + ",".join(f"U+{point:04X}" for point in sorted(glyphs)),
        "--layout-features=*",
        "--name-IDs=*",
        "--flavor=woff2",
        f"--output-file={fonts / f'InterVariable-{name}.woff2'}",
    ])

    with TTFont(fonts / f"InterVariable-{name}.woff2") as built:
        mapped = set(built.getBestCmap())
        if not codepoints.issubset(mapped):
            raise ValueError(f"{name} is missing assigned characters")
        if axes(built) != source_axes:
            raise ValueError(f"{name} has different variation axes from the source")
        manifest[name] = unicode_ranges(codepoints)

(fonts / "InterVariable-subsets.json").write_text(json.dumps(manifest, indent=2) + "\n")
