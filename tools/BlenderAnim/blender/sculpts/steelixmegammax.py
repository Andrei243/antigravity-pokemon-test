# Mega Dynamax Steelix (Steelix-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it dark iron grown over with prisms of violet and cyan, a crown of floating shards, the emblem on its brow.
#   blender --background --factory-startup --python sculpts/steelixmegammax.py -- <the export's Steelix-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#6C6690", "skull", "bowl", "brow", "muz", "rock"); m.colour("#857EAC", "rim", "rib", "cheek", "tusk"); m.colour("#B06AF0", "prism"); m.colour("#6CE8F4", "vein")
    for x, y, u, v, r in ((10, 64, 22, 116, 6.6), (18, 60, 48, 102, 6.0), (26, 50, 62, 70, 5.4), (32, 30, 64, 34, 4.8), (24, 20, 54, 4, 4.2)): m.crystal(x, y, None, u, v, -6, r, "#4FCFE4", "#C07CF4", bone="seg7")
    for i, x in enumerate((-46, -36, -25, -14, -4)): m.crystal(x, 86 + 4 * (i % 2), 0, x - 1, 108 + 8 * (i % 2), 0, 2.8, "#9A7CD8", "#D8C4F8", bone="head")
    m.emblem(-24, 65, 3.8, "#8CEBF4", "#F6F0FF", "#C07CF4"); m.clouds(x=8, rx=36, rd=22); m.wisp(-52, 96, 0, 0.9, 1); m.wisp(-30, 20, 10, 0.9, 1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("steelixmega", lay)
