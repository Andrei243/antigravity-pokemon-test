# Mega Dynamax Lucario (Lucario-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a sphere of aura between its paws, its tassels gone to crystal, blue running to red, the emblem on its chest.
#   blender --background --factory-startup --python sculpts/lucariomegammax.py -- <the export's Lucario-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.orb(-26, 46, 30, 15); m.bolt([(-40, 56, 32), (-46, 62, 32), (-42, 68, 32), (-48, 74, 32)], 0.6); m.bolt([(-12, 38, 36), (-6, 32, 36), (-10, 28, 36)], 0.6)
    for P, c in (([(16, 86, -4), (32, 88, -8), (46, 98, -10), (56, 106, -10), (66, 102, -8), (66, 92, -6)], "head"), ([(18, 76, 2), (34, 82, 0), (48, 82, -2), (60, 78, -4), (64, 68, -4), (54, 63, -2)], "head")):
        m.rod(P[:4], [2.6, 3.6, 4.0, 4.0], "#3C78E0", c, False, 6); m.rod(P[3:], [4.02, 3.8, 1.2], "#D03050", c, False, 6)
    m.emblem(-10, 66, 3.6, CYAN, "#F2FFFF", "#4A9CE8"); m.clouds(); m.wisp(-42, 112, 0, 0.8, 1); m.wisp(36, 46, 14, 0.9, -1)


if __name__ == "__main__":
    grow("lucariomega", lay)
