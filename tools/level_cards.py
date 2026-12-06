#!/usr/bin/env python3
"""Write the level-by-level card grid of a level-set page.

Usage: level_cards.py IMAGE RENDER_DIR [TYPE=ICON[:NAME] ...]

IMAGE is a program image based at $4000. RENDER_DIR is the site path of the
level renders that tools/render_levels.py writes, such as images/levels. Each
TYPE=ICON replaces the icon of one object type with the image at site path
ICON, and TYPE=ICON:NAME also replaces its name. TYPE is a number, decimal or
$-hex.

Prints one card per level index, 0-99: the level's render and, under it, the
objects of its wave script, in ascending type order with the empty slots last.
"""

import sys
from collections import Counter

ORG = 0x4000
WAVE_SCRIPTS = 0x8888    # 8 bytes per level index
LEVEL_LAYOUTS = 0x6754   # 81 bytes per level index
BRICK_ATTRS = 0x9191     # one attribute byte per slot code
CELLS = 81
LEVELS = 100
SLOTS = 8

# The handler dispatch doubles a type into an 8-bit offset, so a type with
# bit 7 set runs the handler of the type without it.
TYPE_MASK = 0x7F

# Object type: the icon's file name on the game graphics page, and its name.
OBJECTS = {
    1: ("gem_fly", "ball gem"),
    2: ("face_monster", "face monster"),
    3: ("ufo", "UFO"),
    4: ("diamond", "diamond"),
    5: ("bowling_ball", "bowling ball"),
    6: ("hive", "hive"),
    7: ("bee", "bee"),
    8: ("capsule", "capsule"),
    9: ("orb_hunt", "orb"),
    10: ("h_rotor", "H-rotor"),
    13: ("wheel", "wheel"),
    14: ("visor", "visor"),
    15: ("starburst", "starburst"),
    16: ("hockey_mask_armed", "hockey mask"),
    17: ("comet", "comet"),
    18: ("warp_gate", "warp gate"),
    19: ("dart", "dart"),
}


def pool(script, icons, names):
    counts = Counter(value & TYPE_MASK for value in script)
    items = []
    for kind in sorted(k for k in counts if k):
        name = names[kind]
        items.append(
            f'<span class="pool-item"><img class="pool-icon" src="{icons[kind]}" '
            f'alt="{name}" width="24" height="24" />&#215;{counts[kind]}</span>')
    if counts[0]:
        items.append(f'<span class="pool-none">empty&#215;{counts[0]}</span>')
    return "".join(items)


def has_hidden_bricks(data, index):
    """True when the level places a brick whose ink equals its paper."""
    base = LEVEL_LAYOUTS - ORG + index * CELLS
    for code in data[base:base + CELLS]:
        attr = data[BRICK_ATTRS - ORG + code]
        if code and attr & 7 == (attr >> 3) & 7:
            return True
    return False


def main():
    if len(sys.argv) < 3:
        raise SystemExit("usage: level_cards.py IMAGE RENDER_DIR [TYPE=ICON[:NAME] ...]")
    data = open(sys.argv[1], "rb").read()
    render_dir = sys.argv[2]
    icons = {kind: f"images/udgs/{icon}.png" for kind, (icon, _) in OBJECTS.items()}
    names = {kind: name for kind, (_, name) in OBJECTS.items()}
    for arg in sys.argv[3:]:
        kind, icon = arg.split("=", 1)
        kind = int(kind[1:], 16) if kind.startswith("$") else int(kind)
        icon, _, name = icon.partition(":")
        icons[kind] = icon
        if name:
            names[kind] = name

    lines = ['<div class="level-grid">']
    for index in range(LEVELS):
        base = WAVE_SCRIPTS - ORG + index * SLOTS
        number = index + 1
        marks = ("with its invisible bricks marked and its spawn cells outlined"
                 if has_hidden_bricks(data, index) else "with its spawn cells outlined")
        lines += [
            '<div class="level-card">',
            f'<div class="level-number">Level {number}</div>',
            f'<div class="level-field"><img alt="Level {number} brick field {marks}" '
            f'src="{render_dir}/level-index-{index:02d}.png" /></div>',
            f'<div class="level-pool">{pool(data[base:base + SLOTS], icons, names)}</div>',
            '</div>',
        ]
    lines.append('</div>')
    print("\n".join(lines))


if __name__ == "__main__":
    main()
