# Mega Dynamax Gyarados (Gyarados-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it crystals of cyan and violet along its back, a whirlpool turning beneath it, the emblem between its horns.
#   blender --background --factory-startup --python sculpts/gyaradosmegammax.py -- <the export's Gyarados-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, u, v, r in ((-22, 62, -28, 92, 4.4), (-12, 64, -12, 100, 5.0), (0, 60, 8, 92, 4.8), (10, 50, 26, 78, 4.4), (20, 38, 42, 58, 4.0), (26, 28, 48, 38, 3.4)): m.crystal(x, y, -8, u, v, -12, r, "#4FCFE8", "#C480F6", bone=m.hit(x, y)[2])
    for r, w, c in ((36, 2.4, "#2E5C8E"), (28, 2.2, "#DCEFF8"), (20, 2.0, "#3E78AC"), (12, 1.6, "#DCEFF8")): m.hoop(4, -10 + (36 - r) * -0.12, 0, r, r * 0.72, w, c, "root", 0, False)
    m.emblem(-32, 47, 3.6, "#8CEBF4", "#F6F0FF", "#8A5CE0"); m.clouds(x=4, rx=44, rd=32, y=-14); m.wisp(-48, 76, 0, 0.8, 1); m.wisp(50, 70, 0, 0.8, -1)


if __name__ == "__main__":
    grow("gyaradosmega", lay)
