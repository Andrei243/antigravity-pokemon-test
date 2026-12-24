# Mega Dynamax Lopunny (Lopunny-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it long ribbons of rose and cream streaming from its brow, its fluff aglow with pink, the emblem at its throat.
#   blender --background --factory-startup --python sculpts/lopunnymegammax.py -- <the export's Lopunny-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for P, w, c in (([(-20, 74, 0), (-26, 104, -6), (0, 124, -10), (28, 112, -12), (52, 120, -10), (66, 104, -6)], 4.6, "#F27AB4"), ([(-16, 76, 2), (-14, 106, -2), (14, 118, -8), (36, 104, -10), (58, 98, -6), (62, 84, -2)], 3.4, "#FBE6B4"), ([(-22, 72, -2), (-36, 90, -8), (-46, 70, -10), (-50, 44, -6)], 3.2, "#F9A8CF")): m.band(P, w, c, "head")
    for p in m.k.parts:
        r, g, b = p["color"]
        if r > 0.75 and g > 0.6 and b > 0.25 and b < 0.75 and not p["name"].startswith("max") and p["bone"] != "head": p["color"] = p["color"] * 0 + (0.93, 0.36, 0.62)
    m.emblem(-15, 57, 3.6, "#8CEBF4", "#FFF7D8", "#E050B8"); m.clouds(x=-10, rx=36, rd=28); m.wisp(38, 34, 10, 0.7, -1, VIOLET, DVIOLET); m.wisp(-52, 28, 6, 0.7, 1, "#9AB8E8", VIOLET)


if __name__ == "__main__":
    grow("lopunnymega", lay)
