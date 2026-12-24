# Mega Dynamax Tyranitar (Tyranitar-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it cracks of cyan and violet light over its hide, a belt of broken rock circling its shoulders, the emblem on its chest.
#   blender --background --factory-startup --python sculpts/tyranitarmegammax.py -- <the export's Tyranitar-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for P, c in (([(-6, 60), (0, 54), (-2, 48), (6, 44)], CYAN), ([(-30, 58), (-34, 50), (-30, 44)], CYAN), ([(-8, 34), (-2, 28), (-6, 20), (0, 14)], MAGENTA), ([(-30, 28), (-34, 20), (-30, 12)], CYAN), ([(14, 16), (22, 14), (28, 18)], CYAN), ([(10, 70), (18, 72), (24, 77)], MAGENTA), ([(-12, 76), (-8, 70), (-12, 66)], CYAN)): m.line(P, 0.7, c)
    m.hoop(-8, 80, 0, 46, 34, 0.5, "#BDB8D8", "body", 6)
    for i in range(10): t = 2 * math.pi * i / 10 + 0.2; m.rock(-8 + 46 * math.cos(t), 80 + 6 * math.cos(t), 34 * math.sin(t), 3.0 + 1.6 * (i % 3), ("#5A586A", "#4A4858", "#6E6A80")[i % 3], "body", i)
    m.emblem(-19, 53, 5.0, "#8CEBF4", "#FFFDF0", "#C060E8"); m.clouds(); m.wisp(40, 44, 16, 0.9, -1); m.wisp(-52, 34, 6, 0.8, 1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("tyranitarmega", lay)
