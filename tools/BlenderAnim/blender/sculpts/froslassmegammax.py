# Mega Dynamax Froslass (Froslass-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a crown of ice, a gown frozen pale, a long crimson sash winding round it, its snow turned to Max cloud.
#   blender --background --factory-startup --python sculpts/froslassmegammax.py -- <the export's Froslass-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#C2E6F6", "low", "hem"); m.colour("#D9F3FC", "blend"); m.colour("#4A2A78", "puff")
    for x, u, v, r in ((-9, -21, 108, 2.6), (-5, -12, 117, 3.0), (0, -2, 125, 3.6), (5, 9, 118, 3.0), (8, 18, 108, 2.6)): m.crystal(x, 90, 0, u, v, 0, r, "#58D8E4", "#D4FBFF", bone="head")
    m.band([(-8, 66, 8), (8, 73, 16), (30, 80, 10), (38, 70, -8), (14, 54, -20), (-20, 40, -10), (-34, 30, 8), (-14, 27, 24), (14, 38, 22), (36, 32, 6), (30, 18, -8)], 4.4, "#A02440", "body")
    m.emblem(-6, 74, 3.4, "#FF8A7A", "#FFF0EA", "#E8405A"); m.clouds(rx=32); m.wisp(-34, 62, 0, 0.7, 1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("froslassmega", lay)
