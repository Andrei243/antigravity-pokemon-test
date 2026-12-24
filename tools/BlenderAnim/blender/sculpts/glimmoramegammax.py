# Mega Dynamax Glimmora (Glimmora-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it petals gone the blue of deep night, a lotus of rose crystal about its heart, shards raining round it.
#   blender --background --factory-startup --python sculpts/glimmoramegammax.py -- <the export's Glimmora-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#18247E", "p0", "p1", "p2", "p3", "p4", "p5"); m.colour("#E85CB8", "skirt")
    for p in m.parts("p"):
        if "v" in p["name"] and p["name"][1].isdigit(): p["color"] = m.k.parts[0]["color"] * 0 + (0.08, 0.75, 0.82)
    m.petals(3, 50, -3, 9, 26, 9, 4.4, "#C046C8", "#F79AE0", 25, 335, 2); m.emblem(4, 50, 5.0, "#F27CE8", "#FFF0FF", "#C040D8", lean=0.8)
    for i, (x, y) in enumerate(((-28, 88), (-20, 78), (24, 100), (34, 60), (-34, 44), (40, 88), (-14, 30))): m.crystal(x, y + 3, 12, x, y - 4, 12, 1.4, "#C67AF0", bone="body", waist=0.5)
    m.clouds(x=0, rx=38, rd=26); m.hoop(0, 6, 0, 26, 19, 1.8, VIOLET, "root", glow=False); m.hoop(0, 3, 0, 18, 13, 1.6, CYAN, "root")


if __name__ == "__main__":
    grow("glimmoramega", lay)
