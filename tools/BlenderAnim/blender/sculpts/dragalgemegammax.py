# Mega Dynamax Dragalge (Dragalge-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it magenta crystals grown the length of its kelp, a glowing emblem at its throat.
#   blender --background --factory-startup --python sculpts/dragalgemegammax.py -- <the export's Dragalge-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#B42A44", "cape"); m.colour("#6A2FA0", "capeR", "capeH")
    for x, y, u, v, r in ((-4, 46, -14, 66, 3.6), (4, 52, -1, 76, 4.0), (12, 56, 8, 80, 3.8), (-12, 38, -26, 52, 3.4), (-17, 30, -34, 34, 3.0), (26, 40, 44, 46, 3.6), (24, 30, 42, 28, 3.2), (16, 24, 30, 12, 3.0)): m.crystal(x, y, None, u, v, None, r, "#8E2CA8", "#F07AF0", bone="body")
    m.emblem(17, 46, 4.8, "#F27CE8", "#FFF0FF", "#46D8F0"); m.clouds(x=4, rx=36); m.wisp(-30, 108, 0, 0.9, 1); m.wisp(40, 112, 0, 0.9, -1); m.rod([(34, 20, 16), (44, 32, 12), (38, 46, 8), (46, 58, 4)], [0.3, 1.6, 1.4, 0.2], CYAN)


if __name__ == "__main__":
    grow("dragalgemega", lay)
