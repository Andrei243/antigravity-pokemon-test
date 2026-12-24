# Mega Dynamax Pyroar (Pyroar-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a second mane of living fire behind the first, the emblem on its brow.
#   blender --background --factory-startup --python sculpts/pyroarmegammax.py -- <the export's Pyroar-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, u, v, r in ((-8, 72, -28, 100, 5.0), (4, 80, 2, 122, 5.4), (22, 66, 50, 92, 5.2), (24, 52, 56, 60, 5.0), (22, 34, 50, 26, 4.8), (-14, 58, -44, 68, 4.8), (-14, 42, -40, 34, 4.4), (4, 22, 8, 4, 3.6)): m.flame(x, y, -6, u, v, -10, r, "#F0502A", "#FFC83A", "head")
    m.emblem(4, 61, 4.2, "#FFB04A", "#FFF6DC", "#F0602A"); m.clouds(); m.wisp(-46, 52, 6, 0.8, 1, VIOLET, DVIOLET); m.wisp(50, 18, 14, 0.8, -1)


if __name__ == "__main__":
    grow("pyroarmega", lay)
