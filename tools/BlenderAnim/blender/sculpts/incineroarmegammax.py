# Mega Dynamax Incineroar (Incineroar-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a ring of fire whirling at the champion's belt, fire at its tail and ears, storm clouds overhead.
#   blender --background --factory-startup --python sculpts/incineroarmegammax.py -- <the export's Incineroar-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.hoop(-6, 30, 0, 32, 26, 2.2, "#FF8A2A", "body", 4); m.hoop(-6, 30, 0, 28, 22, 1.4, "#FFD84A", "body", 4)
    for i in range(11): t = 2 * math.pi * i / 11; x, y, d = -6 + 32 * math.cos(t), 30 + 4 * math.cos(t), 26 * math.sin(t); m.flame(x, y, d, x + 8 * math.cos(t) - 5 * math.sin(t), y + 9, d + 6 * math.sin(t), 2.4, "#FF7A22", "#FFD84A", "body")
    m.flame(24, 44, None, 34, 72, -6, 5.0, bone="tail"); m.flame(-16, 74, None, -26, 92, 0, 3.0, bone="head"); m.flame(-3, 76, None, 2, 96, 0, 3.0, bone="head"); m.emblem(-14, 52, 4.2, "#FFB04A", "#FFF6DC", "#F0602A")
    m.clouds(x=6, rx=34); m.wisp(-34, 112, -4, 1.5, 1); m.wisp(46, 108, -8, 1.4, -1, VIOLET, DVIOLET); m.bolt([(-38, 106, 0), (-34, 98, 0), (-40, 92, 0), (-34, 82, 0)], 0.7, MAGENTA); m.bolt([(46, 100, 0), (42, 92, 0), (48, 86, 0), (43, 76, 0)], 0.7, CYAN)


if __name__ == "__main__":
    grow("incineroarmega", lay)
