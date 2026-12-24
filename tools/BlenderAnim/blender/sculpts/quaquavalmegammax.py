# Mega Dynamax Quaquaval (Quaquaval-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it strings of water pearls looping round it as it dances, the emblem in its crest.
#   blender --background --factory-startup --python sculpts/quaquavalmegammax.py -- <the export's Quaquaval-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.beads(2, 56, 0, 46, 32, 34, 2.0, ("#5CD6EE", "#A8F0FA"), 12, "body"); m.beads(2, 38, 0, 38, 28, 28, 1.8, ("#5CD6EE", "#C8F8FD"), -10, "body"); m.rod([(44, 66, 6), (52, 48, 8), (42, 30, 12), (50, 14, 14)], [1.2, 2.4, 2.2, 0.3], "#5CD6EE", "body", False); m.rod([(-42, 46, 6), (-50, 30, 10), (-42, 14, 14)], [1.2, 2.2, 0.3], "#5CD6EE", "body", False)
    m.emblem(8, 84, 4.2, "#8CEBF4", "#FFF7D8", "#F0853A"); m.clouds(rx=34); m.wisp(-36, 108, 0, 0.9, 1); m.wisp(44, 102, -4, 0.8, -1)


if __name__ == "__main__":
    grow("quaquavalmega", lay)
