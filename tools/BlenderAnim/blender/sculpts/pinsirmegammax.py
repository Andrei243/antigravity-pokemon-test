# Mega Dynamax Pinsir (Pinsir-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it violet crystal teeth inside its horns, wings like hot amber, the emblem set in its side.
#   blender --background --factory-startup --python sculpts/pinsirmegammax.py -- <the export's Pinsir-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#F39A28", "wR", "wL"); m.colour("#F8B848", "caseR", "caseL")
    for x, y, u, v, r in ((-19, 88, -7, 84, 2.2), (-18, 79, -6, 74, 2.4), (-17, 70, -6, 62, 2.8), (4, 92, -4, 90, 2.2), (4, 83, -4, 79, 2.4), (5, 73, -4, 67, 2.8)): m.crystal(x, y, None, u, v, None, r, "#6E2CC0", "#C68CFA", bone="head", waist=0.35, sides=5)
    m.crystal(-20, 60, None, -34, 88, None, 3.0, "#6E2CC0", "#C68CFA", bone="head"); m.crystal(10, 60, None, 26, 90, None, 3.0, "#6E2CC0", "#C68CFA", bone="head"); m.emblem(5, 40, 4.2, "#FFB04A", "#FFE9D0", "#D8324A"); m.clouds(x=-2, rx=34, rd=24); m.wisp(-46, 34, 10, 0.8, 1); m.wisp(44, 24, 10, 0.8, -1)


if __name__ == "__main__":
    grow("pinsirmega", lay)
