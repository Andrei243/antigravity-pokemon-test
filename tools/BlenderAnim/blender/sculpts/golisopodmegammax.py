# Mega Dynamax Golisopod (Golisopod-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a tall blade of violet crystal on its helm, the emblem open on its chest.
#   blender --background --factory-startup --python sculpts/golisopodmegammax.py -- <the export's Golisopod-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.crystal(-2, 74, None, -4, 126, -4, 7.6, "#7A4CD0", "#CDB4FA", bone="head", waist=0.6); m.crystal(-9, 72, None, -20, 104, None, 4.2, "#7A4CD0", "#CDB4FA", bone="head"); m.crystal(6, 72, None, 16, 102, None, 4.2, "#7A4CD0", "#CDB4FA", bone="head")
    m.crystal(-16, 78, -6, -28, 116, -10, 3.4, "#7A4CD0", "#CDB4FA", bone="body"); m.emblem(-2, 39, 5.0, "#B79AF6", "#FFFDF2", "#6E48C8"); m.clouds(x=0, rx=34, rd=26); m.wisp(-44, 34, 6, 0.9, 1); m.wisp(44, 24, 6, 0.9, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("golisopodmega", lay)
