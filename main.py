"""Baccarat Rouge 540: Write the Home Recipe (make.fun entry).

Writes one DIY inspired-by perfume recipe to $MAKEFUN_OUTPUT_DIR/entry.txt.

The recipe is held as structured data -- each material with its layer,
weight in grams and share of the 6.00 g concentrate -- and rendered into
plain text. Rendering from data (instead of a pasted blob) keeps the
arithmetic checkable: the program verifies the concentrate sums to 6.00 g,
the shares sum to 100%, and the finished 30.00 g blend is 20% concentrate
before it writes anything. Output is deterministic and under the 1000
character gate.
"""

import os
import sys

# Concentrate: 6.00 g total. Shares are percent of the concentrate.
# Order is the blending order: base first, then heart, then top, with the
# most volatile material (saffron) last.
MATERIALS = [
    # (layer, name, grams, percent of concentrate)
    ("BASE", "ambroxan", 1.38, 23),
    ("BASE", "Atlas cedarwood", 0.90, 15),
    ("BASE", "fir balsam", 0.60, 10),
    ("BASE", "sugar-cane accord", 0.48, 8),
    ("BASE", "oakmoss absolute, low-atranol", 0.06, 1),
    ("HEART", "amberwood", 1.20, 20),
    ("HEART", "ambergris accord", 0.60, 10),
    ("TOP", "jasmine absolute", 0.72, 12),
    ("TOP", "saffron absolute", 0.06, 1),
]

CONCENTRATE_G = 6.00
ALCOHOL_G = 24.00
FINISHED_G = 30.00
STRENGTH_PCT = 20
MACERATION_WEEKS = 4

# The public notes this bounty names. Every one must appear in the blend;
# a missing note would fail the brief's first criterion outright.
REQUIRED_NOTES = {
    "saffron", "jasmine", "amberwood", "ambergris", "fir balsam",
    "cedarwood", "sugar-cane", "ambroxan", "oakmoss",
}


def check_arithmetic():
    """Fail loudly if the formula does not add up; a recipe whose numbers
    lie is worse than no recipe."""
    names = " ".join(m[1].lower() for m in MATERIALS)
    missing = sorted(n for n in REQUIRED_NOTES if n not in names)
    if missing:
        raise ValueError(f"public notes missing from blend: {missing}")
    total = round(sum(m[2] for m in MATERIALS), 2)
    if total != CONCENTRATE_G:
        raise ValueError(f"concentrate sums to {total} g, not {CONCENTRATE_G} g")
    shares = sum(m[3] for m in MATERIALS)
    if shares != 100:
        raise ValueError(f"shares sum to {shares}%, not 100%")
    if round(CONCENTRATE_G + ALCOHOL_G, 2) != FINISHED_G:
        raise ValueError("concentrate + alcohol != finished weight")
    if round(CONCENTRATE_G / FINISHED_G * 100) != STRENGTH_PCT:
        raise ValueError("finished strength is not 20%")


def layer_line(layer):
    parts = [m for m in MATERIALS if m[0] == layer]
    rendered = ", ".join(
        f"{name} {grams:.2f}g ({pct}%)" for _, name, grams, pct in parts
    )
    return f"{layer}: {rendered}."


def build_entry():
    check_arithmetic()
    lines = [
        "Baccarat Rouge 540, inspired-by \u2014 original blend from the "
        "public notes, not the commercial formula. "
        f"{FINISHED_G:.0f}g EDP at {STRENGTH_PCT}%: {CONCENTRATE_G:.2f}g "
        f"concentrate + {ALCOHOL_G:.2f}g perfumer's alcohol 96%. "
        "Weigh on a 0.01g scale. ",
        layer_line("BASE") + " ",
        layer_line("HEART") + " ",
        layer_line("TOP") + " ",
        "Warm ambroxan in the alcohol at 35C (water bath, no flame) till "
        "clear; cool, stir in base, then heart, then top, saffron last. "
        f"Cap, shake 1 min, macerate {MACERATION_WEEKS} weeks cool and dark, "
        "shaking weekly; chill 24h, coffee-filter into an amber spray "
        "bottle, rest 48h; ready when a strip smells rounded, not raw. "
        "Saffron over jasmine, amberwood-ambergris heart, sweet woody "
        "ambroxan drydown. Wear 2 sprays on warm skin; patch-test 24h "
        "first. Alcohol is flammable: ventilate, no flame. Store capped, "
        "cool and dark, away from children.",
    ]
    text = "".join(lines)
    if not 1 <= len(text) <= 1000:
        raise ValueError(f"entry is {len(text)} chars, outside 1-1000")
    return text


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    text = build_entry()
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print(f"wrote {path} ({len(text)} chars)")


if __name__ == "__main__":
    sys.exit(main())
