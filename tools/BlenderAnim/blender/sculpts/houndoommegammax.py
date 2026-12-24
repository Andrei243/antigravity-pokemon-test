# Mega Dynamax Houndoom (Houndoom-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it ember crystals and violet fire along its spine, the emblem burning on its brow.
#   blender --background --factory-startup --python sculpts/houndoommegammax.py -- <the export's Houndoom-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, d, u, v, r in ((-2, 56, -16, -18, 84, 4.4), (6, 60, -20, 2, 102, 4.8), (14, 58, -18, 24, 92, 4.6), (18, 50, -22, 38, 76, 4.2), (-6, 48, -22, -28, 68, 3.8)): m.crystal(x, y, d, u, v, d - 4, r, "#8A3CB8", "#FF9A52", bone="body")
    for x, y, d, u, v, r in ((2, 60, -18, -8, 96, 4.0), (10, 60, -20, 14, 108, 4.4), (18, 54, -20, 34, 88, 3.8), (-4, 52, -20, -28, 80, 3.6)): m.flame(x, y, d, u, v, d - 6, r, "#A24AE0", "#FF8A3A", "body")
    m.emblem(6, 74, 3.4, "#FF8A4A", "#FFEAD8", "#E83A2A"); m.clouds(); m.wisp(-38, 40, 6, 0.8, 1); m.wisp(38, 54, 0, 0.8, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("houndoommega", lay)
