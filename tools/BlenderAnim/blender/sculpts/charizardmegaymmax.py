# Mega Dynamax Charizard Y (Charizard-Mega-Y-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a small sun held in burning ribs at its breast, molten edges to its wings, the emblem on its brow.
#   blender --background --factory-startup --python sculpts/charizardmegaymmax.py -- <the export's Charizard-Mega-Y-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    d = m.hit(1, 52)[0]; m.petals(1, 52, d + 1.0, 3.0, 8.0, 12, 1.5, "#FF8A2A", "#FFC04A", 0, 360, 1.0, "body"); m.puff(1, 52, d + 1.6, 4.4, "#FFE487", 0.7, "body")
    for sd in (1, -1):
        for y, r in ((58, 0.9), (52, 1.0), (46, 0.9)): d = m.hit(1, y)[0]; m.rod([(1 + sd * 15, y + 3, d - 7), (1 + sd * 13, y + 1, d + 1), (1 + sd * 7, y - 1, d + 4)], [0.8, r * 1.5, 0.3], "#FF8A2A", "body")
    for x, y, u, v, b in ((-26, 58, -34, 70, "wingL"), (-20, 62, -26, 78, "wingL"), (18, 66, 26, 82, "wingR"), (24, 62, 34, 74, "wingR")): m.flame(x, y, None, u, v, None, 2.4, bone=b)
    m.flame(38, 28, None, 48, 76, -4, 5.4, bone="flame"); m.emblem(-8, 84, 3.0, "#FFB04A", "#FFF6DC", "#F0602A"); m.clouds(); m.wisp(-50, 98, 0, 0.8, 1); m.wisp(50, 104, -8, 0.8, -1)


if __name__ == "__main__":
    grow("charizardmegay", lay)
