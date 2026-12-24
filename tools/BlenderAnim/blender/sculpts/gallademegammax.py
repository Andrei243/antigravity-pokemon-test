# Mega Dynamax Gallade (Gallade-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it blades of light grown out of both elbows, a cape gone lilac, the emblem burning on its heart.
#   blender --background --factory-startup --python sculpts/gallademegammax.py -- <the export's Gallade-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#D3C0F4", "cape"); m.colour("#A98BDA", "fold"); m.colour("#A6F1F7", "bladeW")
    m.crystal(-29, 58, None, -48, 108, None, 4.6, "#6FDDEB", "#C8FAFD", bone="armL", waist=0.4); m.crystal(6, 67, None, -22, 102, -14, 3.8, "#6FDDEB", "#C8FAFD", bone="armR", waist=0.4)
    m.emblem(-6, 57, 4.6, "#FF7A5A", "#FFE9D8", "#F0502E"); m.clouds(); m.wisp(-42, 50, 0, 0.9, 1); m.wisp(30, 78, -10, 0.7, 1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("gallademega", lay)
