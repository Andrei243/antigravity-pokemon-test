# Mega Dynamax Gardevoir (Gardevoir-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it its gown become a dome of stained glass with a rose window, clouds about its waist and hem.
#   blender --background --factory-startup --python sculpts/gardevoirmegammax.py -- <the export's Gardevoir-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#D9B8F6", "gown"); m.colour("#A9C8F6", "train"); m.colour("#F2B2E2", "petal0", "petal2"); m.colour("#B9A2F4", "petal1"); m.colour("#A6E4F4", "petal3")
    m.emblem(-15, 40, 11, "#8E62D0", "#F8CFF2", "#5CD6EE", lean=0.25, lift=1.2); m.ring(-15, 40, m.hit(-15, 40)[0] + 3.4, 6.2, 0.55, "#8E62D0")
    for P in ([(-32, 48), (-34, 30), (-32, 12), (-28, 3)], [(-24, 24), (-23, 12), (-20, 3)], [(-12, 24), (-11, 12), (-8, 3)], [(-2, 56), (3, 40), (7, 22), (10, 6)]): m.line(P, 0.65, "#8E62D0", "body", glow=False)
    for P in ([(-12, 58), (-16, 40), (-20, 22), (-22, 6)], [(-6, 58), (-6, 40), (-7, 22), (-7, 6)], [(0, 58), (4, 40), (7, 22), (9, 6)], [(-15, 44), (-6, 42), (3, 44)], [(-19, 24), (-7, 21), (7, 24)]): m.line(P, 0.65, "#8E62D0", "body", glow=False, back=True)
    d = m.hit(-6, 32, True)[0]; m.ring(-6, 32, d - 2.6, 7.5, 0.7, "#8E62D0"); m.star(-6, 32, d - 2.4, 6.6, "#5CD6EE", 6, 0.45, 2.4)
    m.emblem(-15, 73, 3.4, "#FF8A8A", "#FFEDEA", "#E8304A"); m.clouds(rx=40); m.wisp(-34, 26, 24, 1.1, 1); m.wisp(34, 30, 14, 1.1, -1); m.wisp(-46, 70, 0, 0.6, 1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("gardevoirmega", lay)
