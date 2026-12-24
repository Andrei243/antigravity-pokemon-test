# Mega Dynamax Pidgeot (Pidgeot-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it crest, plumes and tail gone to coral crystal, the emblem on its breast, clouds in the air beneath it.
#   blender --background --factory-startup --python sculpts/pidgeotmegammax.py -- <the export's Pidgeot-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#F47A8E", "tailhair", "crest", "whisk"); m.colour("#F9A86A", "plume")
    for i, (u, v) in enumerate(((60, 56), (66, 46), (68, 36), (64, 26), (56, 18))): m.crystal(18, 40 - i * 2, None, u, v, -8, 3.6, ("#E85A7E", "#F0824E")[i % 2], "#8CD8F0", bone="tail")
    m.rod([(-18, 62, 0), (-6, 88, -6), (14, 108, -10), (38, 112, -12), (54, 104, -10)], [2.4, 3.4, 3.2, 2.0, 0.2], "#F47AA8", "head", False); m.rod([(-20, 58, 4), (-12, 80, 0), (0, 98, -4), (14, 120, -8)], [2.0, 2.8, 2.2, 0.2], "#F9A86A", "head", False)
    m.emblem(-16, 22, 5.0, "#8CE4F4", "#FFFDF0", "#F0705A"); m.clouds(x=-6, rx=36, rd=22, y=-14); m.wisp(-52, 58, 6, 0.8, 1); m.wisp(48, 74, -4, 0.8, -1)


if __name__ == "__main__":
    grow("pidgeotmega", lay)
