# Mega Dynamax Meganium (Meganium-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a sunflower of golden crystal blooming at its back, the emblem on its breast.
#   blender --background --factory-startup --python sculpts/meganiummegammax.py -- <the export's Meganium-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.petals(10, 62, -20, 14, 50, 15, 6.0, "#E9A526", "#FFE27A", -30, 212, -6, "body"); m.petals(10, 62, -17, 12, 38, 12, 5.4, "#D98A1C", "#FFD257", -20, 200, -4, "body"); m.puff(10, 62, -16, 14, "#A8691C", 1.0, "body")
    m.emblem(-4, 24, 4.6, "#F6D95A", "#F2FFE8", "#35B27A"); m.clouds(); m.wisp(-44, 70, 6, 0.9, 1, VIOLET, DVIOLET); m.wisp(50, 40, 6, 0.9, -1)


if __name__ == "__main__":
    grow("meganiummega", lay)
