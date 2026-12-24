# Mega Dynamax Cinderace (Cinderace-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it fire pouring from its ears and boots, ember crystals about its fireball, the emblem in its ruff.
#   blender --background --factory-startup --python sculpts/cinderacemegammax.py -- <the export's Cinderace-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.flame(18, 94, None, 48, 116, -8, 5.0, bone="head"); m.flame(4, 96, None, 20, 128, -6, 4.8, bone="head"); m.petals(-23, 61, None, 5, 13, 7, 2.4, "#8A3CC8", "#F07AE0", 15, 345, 3, "armL" if "armL" in m.k.bones else "body", 5); m.flame(-4, 8, None, -18, 26, 4, 3.0, bone="legL" if "legL" in m.k.bones else "body"); m.flame(-28, 34, None, -42, 48, 4, 2.8, bone="legR" if "legR" in m.k.bones else "body")
    m.emblem(-8, 50, 4.0, "#FFB04A", "#FFF6DC", "#F0602A"); m.clouds(rx=33); m.wisp(-40, 90, 0, 0.8, 1); m.wisp(44, 40, 8, 0.9, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("cinderacemega", lay)
