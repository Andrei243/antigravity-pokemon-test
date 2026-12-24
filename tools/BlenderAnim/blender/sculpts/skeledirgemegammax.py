# Mega Dynamax Skeledirge (Skeledirge-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a great crown of ember crystals and fire above the first, spirit fire along its back, the emblem at its throat.
#   blender --background --factory-startup --python sculpts/skeledirgemegammax.py -- <the export's Skeledirge-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    h = m.hit(-28, 60)[0] - 14; m.hoop(-29, 66, h, 25, 20, 1.6, "#FFB04A", "head")
    for i in range(12): t = 2 * math.pi * (i + 0.5) / 12; c, z = math.cos(t), math.sin(t); m.crystal(-29 + 24 * c, 66, h + 19 * z, -29 + 38 * c, 94 + 8 * (i % 2) - 6 * z, h + 28 * z, 4.0, "#E8702A", "#F6A8E8", bone="head")
    m.flame(-34, 76, h, -40, 118, h, 6.0, "#A24AE0", "#FF9A3A", "head"); m.flame(-24, 76, h, -18, 124, h, 6.4, "#FF7A22", "#FFD84A", "head"); m.flame(10, 44, None, 4, 68, 0, 3.4, "#7C62D8", "#8CEBF4", "body"); m.flame(28, 42, None, 28, 66, 0, 3.4, "#7C62D8", "#8CEBF4", "body"); m.flame(58, 82, None, 66, 108, 0, 4.0, "#A24AE0", "#FF9A3A", "tail")
    m.emblem(-22, 22, 5.4, "#FFB04A", "#FFF6DC", "#F0602A"); m.clouds(size=1.2)


if __name__ == "__main__":
    grow("skeledirgemega", lay)
