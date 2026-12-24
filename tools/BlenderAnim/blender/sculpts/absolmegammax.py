# Mega Dynamax Absol (Absol-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it feathers of ice crystal over its wings, the emblem on its brow, clouds about its legs.
#   blender --background --factory-startup --python sculpts/absolmegammax.py -- <the export's Absol-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for p in m.parts("wingR", "wingL"): p["tint"] = None; m.colour(("#A6DCF0", "#D2F2FB")[int(p["name"][-1]) % 2], p["name"])
    m.colour("#A9DDF0", "wingb")
    for x, y, u, v, r in ((8, 66, 16, 104, 4.4), (12, 66, 28, 110, 5.0), (15, 63, 40, 104, 5.0), (17, 59, 48, 92, 4.8), (18, 55, 50, 78, 4.2)): m.crystal(x, y, -4, u, v, -12, r, "#A8DCEE", "#ECFBFF", bone="wingR" if "wingR" in m.k.bones else "body", waist=0.6, sides=4)
    for x, y, u, v, r in ((-18, 66, -40, 96, 4.0), (-20, 62, -48, 82, 3.8), (-20, 58, -50, 68, 3.4)): m.crystal(x, y, -14, u, v, -18, r, "#A8DCEE", "#ECFBFF", bone="wingL" if "wingL" in m.k.bones else "body", waist=0.6, sides=4)
    m.emblem(-22, 75, 3.4, "#8CEBF4", "#FFFFFF", "#7AA8D8"); m.clouds(); m.wisp(-34, 112, 0, 0.8, 1); m.wisp(44, 54, 0, 0.8, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("absolmega", lay)
