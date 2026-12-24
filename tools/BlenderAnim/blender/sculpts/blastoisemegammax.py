# Mega Dynamax Blastoise (Blastoise-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it its cannon and arm guns turned to water-filled crystal, two more barrels on its shell, the emblem on its breast.
#   blender --background --factory-startup --python sculpts/blastoisemegammax.py -- <the export's Blastoise-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#9AF4F8", "cannon"); m.colour("#D8FCFF", "bore", glow=True); m.colour("#9AF4F8", "gunarm")
    m.barrel((30, 80, -12), (26, 112, -10), 8.5, "#9AF4F8", bone="body", rim="#C9CDD2"); m.barrel((6, 88, -30), (-16, 108, -30), 6.5, "#9AF4F8", bone="body", rim="#C9CDD2")
    m.emblem(-6, 38, 6.0, "#FF9ADF", "#FFF7D8", "#35B7F0"); m.clouds(); m.wisp(-44, 74, 0, 0.9, 1); m.wisp(40, 34, 18, 0.9, -1, VIOLET, DVIOLET); m.rod([(-30, 20, 24), (-40, 30, 20), (-34, 40, 16)], [0.4, 1.4, 0.2], CYAN)


if __name__ == "__main__":
    grow("blastoisemega", lay)
