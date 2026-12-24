# Mega Dynamax Aggron (Aggron-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a keep of crystal towers on its back, crystal at its shoulders and knees, the emblem in its breastplate.
#   blender --background --factory-startup --python sculpts/aggronmegammax.py -- <the export's Aggron-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for x, y, d, u, v, r in ((8, 66, -12, 8, 124, 6.5), (-4, 70, -16, -8, 112, 4.8), (20, 60, -14, 25, 113, 5.6), (30, 48, -14, 41, 96, 5.0), (34, 36, -14, 50, 74, 4.4)): m.crystal(x, y, d, u, v, d - 4, r, "#BFDCEC", "#EEF9FF", bone="body", waist=0.82)
    m.crystal(16, 62, 10, 26, 88, 8, 3.4, "#BFDCEC", "#EEF9FF", bone="armR"); m.crystal(-31, 56, 8, -42, 80, 6, 3.4, "#BFDCEC", "#EEF9FF", bone="armL"); m.crystal(24, 22, 14, 36, 36, 16, 3.2, "#BFDCEC", "#EEF9FF", bone="legR"); m.crystal(-26, 22, 14, -38, 36, 16, 3.2, "#BFDCEC", "#EEF9FF", bone="legL")
    m.emblem(-4, 50, 5.4, CYAN, "#FFD9F4", "#F2558C"); m.clouds(); m.wisp(-42, 104, 0, 0.9, 1); m.wisp(44, 104, -8, 0.8, -1)


if __name__ == "__main__":
    grow("aggronmega", lay)
