# Mega Dynamax Salamence (Salamence-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it its crescent wing cut from ruby, streaks of red light trailing from the points, the emblem on its breast.
#   blender --background --factory-startup --python sculpts/salamencemegammax.py -- <the export's Salamence-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#CE2444", "wing"); g = [(-44, 82), (-30, 92), (-12, 98), (8, 97), (28, 90), (44, 76), (54, 56), (53, 36), (42, 18), (24, 6), (2, 4), (-20, 10), (-38, 22), (-52, 42)]
    for i, ((x, y), (u, v)) in enumerate(zip(g[:-1], g[1:])):
        for k, r, c, c2 in ((0.93, 5.0, "#B01838", "#EE5E72"), (0.74, 4.2, "#8E1230", "#D8304E")):
            if i == 0 or k < 0.8 and not 3 <= i <= 9: continue
            m.crystal(x * k, 50 + (y - 50) * k, m.hit(x * k, 50 + (y - 50) * k)[0], x * k + (u - x) * 1.25, 50 + (y - 50) * k + (v - y) * 1.25, m.hit(x * k * 0.98, 50 + (y - 50) * k)[0] + 1.5, r, c, c2, "body", 0.45, sides=5)
    for P in ([(-44, 88, 0), (-54, 78, 4), (-60, 62, 8)], [(-52, 60, 0), (-59, 46, 4), (-60, 30, 8)], [(46, 62, 0), (57, 72, -4), (61, 88, -8)]): m.rod(P, [1.4, 1.1, 0.2], "#FF7A6A", "body")
    m.emblem(-13, 37, 4.4, "#8CEBF4", "#FFF0F0", "#E8304A"); m.clouds(x=4, rx=44, rd=24); m.wisp(-44, 96, 0, 0.9, 1, VIOLET, DVIOLET); m.wisp(58, 8, 10, 1.0, -1)


if __name__ == "__main__":
    grow("salamencemega", lay)
