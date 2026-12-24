# Mega Dynamax Rillaboom (Rillaboom-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a hollow log slung across its back, its rings alight, vines about it, the emblem on its strap.
#   blender --background --factory-startup --python sculpts/rillaboommegammax.py -- <the export's Rillaboom-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.barrel((-28, 86, -42), (38, 102, 10), 20, "#7A5430", "#F2D8A8", "body", seg=18, rings=((0.70, "#F2A8D8"), (0.56, "#F7D08A"), (0.42, "#A8F0FA"), (0.28, "#C9A2F6"), (0.14, "#FFFFFF")))
    [m.rod([(x, 74, -10), (x - 4, 100, -8), (x + 2, 116, -24), (x + 8, 104, -46)], [1.4, 1.8, 1.8, 1.0], "#3E7A34", "body", False) for x in (-16, 6, 26)]
    m.emblem(0, 53, 4.6, "#8CEBF4", "#FFF6DC", "#F0985A"); m.clouds(size=0.95, cols=(CRIMSON, DEEP, VIOLET, "#6E6A80")); m.wisp(-48, 100, 0, 0.8, 1); m.wisp(50, 66, 14, 0.8, -1)


if __name__ == "__main__":
    grow("rillaboommega", lay)
