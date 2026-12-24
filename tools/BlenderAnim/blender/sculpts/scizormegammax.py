# Mega Dynamax Scizor (Scizor-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it four great wings of violet and amber crystal, the emblem on its breast.
#   blender --background --factory-startup --python sculpts/scizormegammax.py -- <the export's Scizor-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, u, v, r in ((5, 74, 46, 124, 8.6), (-7, 74, -44, 122, 8.6), (6, 60, 40, 34, 6.0), (-8, 60, -40, 36, 6.0)):
        m.crystal(x, y, -10, u, v, -18, r, "#7E50D8", "#C49AF6", bone="body", waist=0.62, sides=4); m.crystal(x + (u - x) * 0.18, y + (v - y) * 0.18, -10 + r * 0.42, x + (u - x) * 0.82, y + (v - y) * 0.82, -14 + r * 0.3, r * 0.42, "#F08A4A", "#F9C08A", bone="body", waist=0.55, sides=4)
    m.emblem(-1, 69, 4.0, "#8CEBF4", "#FFF0E0", "#F0602A"); m.clouds(rx=34); m.wisp(-46, 40, 6, 0.8, 1); m.wisp(46, 56, 0, 0.8, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("scizormega", lay)
