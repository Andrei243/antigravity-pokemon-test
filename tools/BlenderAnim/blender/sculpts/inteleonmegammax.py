# Mega Dynamax Inteleon (Inteleon-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a gunsight of light before its lens, ghostly fire at its coat, the emblem on its shirt.
#   blender --background --factory-startup --python sculpts/inteleonmegammax.py -- <the export's Inteleon-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.ring(-32, 74, 26, 9, 0.8, CYAN, "head"); m.ring(-32, 74, 26, 4.6, 0.5, "#D8FCFF", "head"); [m.rod([(-32 + a * 5, 74 + b * 5, 26), (-32 + a * 14, 74 + b * 14, 26)], [0.6, 0.25], CYAN, "head") for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; m.rod([(-6, 73, None or m.hit(-3, 73)[0] + 1), (-30, 74, 26)], [0.5, 0.9], "#A8F4FA", "head")
    m.emblem(-6, 49, 3.6, CYAN, "#F2FFFF", "#2A8AE0"); m.flame(14, 22, None, 28, 46, -4, 3.4, "#7C62D8", "#8CEBF4", "body"); m.flame(-14, 16, None, -26, 40, 4, 3.0, "#4FD6EA", None, "body"); m.flame(4, 12, None, 16, 32, 10, 2.8, "#4FD6EA", None, "body"); m.clouds(); m.wisp(-34, 104, 0, 0.7, 1); m.wisp(34, 108, -8, 0.7, -1)


if __name__ == "__main__":
    grow("inteleonmega", lay)
