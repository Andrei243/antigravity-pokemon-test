# Mega Dynamax Meowscarada (Meowscarada-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a rose of pink crystal floating at its paw, swathes of spell light round it, the emblem in its collar.
#   blender --background --factory-startup --python sculpts/meowscaradamegammax.py -- <the export's Meowscarada-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.petals(23, 104, 2, 3, 15, 8, 5.0, "#E0408E", "#FFB4DC", 0, 360, 4, "armR", 4); m.petals(23, 104, 6, 1, 9, 6, 4.0, "#F06AB0", "#FFD8EC", 30, 390, 6, "armR", 4); m.puff(23, 104, 10, 3.4, "#C82A78", 1.0, "armR")
    m.rod([(26, 18, 26), (38, 26, 24), (48, 40, 14), (50, 56, 2)], [0.2, 1.5, 1.5, 0.2], CYAN); m.rod([(-36, 16, 20), (-46, 36, 10), (-40, 58, 0)], [0.3, 2.0, 0.2], VIOLET, None, False); m.emblem(-2, 69, 3.6, "#F9A8CF", "#FFF6E8", "#F0705A"); m.clouds(rx=38); m.wisp(-38, 104, 0, 0.8, 1); m.wisp(50, 46, 4, 0.8, -1)


if __name__ == "__main__":
    grow("meowscaradamega", lay)
