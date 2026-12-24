# Mega Dynamax Primarina (Primarina-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a necklace of prism orbs floating round it, the emblem in its coral crown.
#   blender --background --factory-startup --python sculpts/primarinamegammax.py -- <the export's Primarina-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.hoop(4, 50, 0, 58, 38, 0.6, "#B9B4F6", "body", 9); m.beads(4, 50, 0, 58, 38, 11, 3.4, ("#B78CF4", "#8CD8F6", "#F2B2E8"), 9, "body")
    m.emblem(-7, 82, 3.8, "#C9B4FA", "#F6FBFF", "#5CC4F0"); m.clouds(size=1.25, rx=50, rd=34); m.wisp(56, 44, 20, 1.2, -1); m.wisp(-52, 20, 24, 1.0, 1)


if __name__ == "__main__":
    grow("primarinamega", lay)
