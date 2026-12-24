# Mega Dynamax Charizard X (Charizard-Mega-X-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it blue fire streaming from its horns and jaw, a greater flame at its tail, the emblem on its belly.
#   blender --background --factory-startup --python sculpts/charizardmegaxmmax.py -- <the export's Charizard-Mega-X-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, u, v, r, b in ((-39, 88, -46, 120, 3.4, "head"), (-30, 88, -26, 124, 3.8, "head"), (-20, 86, -4, 122, 4.4, "head"), (40, 44, 48, 78, 5.0, "tail" if "flame" not in m.k.bones else "flame")): m.flame(x, y, None, u, v, None, r, "#2A8CF0", "#A8F2FF", b)
    m.emblem(-14, 36, 5.2, "#5A9CF0", "#E8F6FF", "#2A5CC8"); m.clouds(); m.wisp(-50, 44, 8, 0.9, 1); m.wisp(52, 96, -8, 0.9, -1); m.rod([(-44, 10, 14), (-54, 22, 10), (-48, 36, 6)], [0.3, 1.6, 0.2], CYAN)


if __name__ == "__main__":
    grow("charizardmegax", lay)
