# Mega Dynamax Skarmory (Skarmory-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it blades of ruby and topaz fanned from its wings, lightning beneath it, the emblem on its flank.
#   blender --background --factory-startup --python sculpts/skarmorymegammax.py -- <the export's Skarmory-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    for i, (x, y, u, v) in enumerate(((20, 80, 52, 116), (18, 72, 58, 100), (16, 64, 58, 82), (14, 58, 52, 66), (2, 80, 14, 124), (-6, 72, -10, 110))): m.crystal(x, y, -2 - i, u, v, -8 - i * 2, 4.4, ("#D82A4E", "#D8981E")[i % 2], ("#FF8A9A", "#FFE08A")[i % 2], bone="wingR", waist=0.5, sides=4)
    m.bolt([(-20, 26, 10), (-26, 18, 10), (-20, 12, 10), (-28, 2, 10)]); m.bolt([(40, 34, 0), (48, 26, 0), (42, 18, 0), (50, 8, 0)]); m.emblem(-2, 42, 5.0, "#F2C84A", "#F2FFFF", "#D8402A"); m.clouds(x=6, rx=38, rd=24); m.wisp(-34, 82, 4, 0.8, 1); m.wisp(56, 48, 0, 0.8, -1)


if __name__ == "__main__":
    grow("skarmorymega", lay)
