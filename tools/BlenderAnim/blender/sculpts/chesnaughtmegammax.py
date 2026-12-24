# Mega Dynamax Chesnaught (Chesnaught-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a crest of crystals green at the root and violet at the point along the shell, the emblem in its beard.
#   blender --background --factory-startup --python sculpts/chesnaughtmegammax.py -- <the export's Chesnaught-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, u, v, r in ((-22, 80, -44, 98, 4.0), (-14, 88, -26, 113, 4.8), (-4, 92, -9, 121, 5.4), (8, 94, 9, 130, 6.4), (21, 92, 29, 122, 5.6), (33, 84, 48, 110, 5.0), (40, 72, 61, 92, 4.4)): m.crystal(x, y, -10, u, v, -14, r, "#4C9A48", "#BE62E6", bone="body")
    m.crystal(28, 72, None, 34, 100, None, 4.6, "#4C9A48", "#BE62E6", bone="body"); m.crystal(-16, 84, 12, -20, 102, 12, 3.4, "#4C9A48", "#BE62E6", bone="body")
    m.emblem(-18, 41, 4.6, "#D978F0", "#FFF0FF", "#8E4AD6"); m.clouds(); m.wisp(-52, 88, 4, 1.0, 1); m.wisp(56, 70, 4, 0.9, -1)


if __name__ == "__main__":
    grow("chesnaughtmega", lay)
