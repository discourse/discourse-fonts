"""Rebuild the Inter web fonts with fonttools[woff] from the original WOFF2."""

import json
from pathlib import Path
import subprocess

from fontTools import subset
from fontTools.ttLib import TTFont

fonts = Path(__file__).resolve().parents[1] / "vendor/assets/fonts"
source = fonts / "InterVariable.woff2"
# Use the same ordered manifest that Discourse uses for its CSS.
manifest = subprocess.check_output(
    ["ruby", "-rjson", "-r./lib/discourse_fonts", "-e",
     "puts JSON.generate(DiscourseFonts::INTER_SUBSETS)"],
    cwd=fonts.parents[2],
)
ranges = json.loads(manifest)
with TTFont(source) as font:
    remaining = set(font.getBestCmap())

for name, descriptor in reversed(ranges.items()):
    codepoints = remaining.intersection(subset.parse_unicodes(descriptor))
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

if remaining:
    raise ValueError(f"Font manifest omits {len(remaining)} source codepoints")
