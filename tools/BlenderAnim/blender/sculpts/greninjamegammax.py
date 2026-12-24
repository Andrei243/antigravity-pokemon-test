# Mega Dynamax Greninja (Greninja-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it a vast shuriken of water standing behind it, the emblem at its breast.
#   blender --background --factory-startup --python sculpts/greninjamegammax.py -- <the export's Greninja-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.star(2, 58, -24, 66, "#35C9DC", 4, 0.36, 4, 0.38, glow=False); m.star(2, 58, -28.6, 46, "#7CEAF2", 4, 0.34, 1.6, 0.38); m.ring(2, 58, -30, 13, 1.4, "#D8FCFF"); m.star(2, 58, -19.6, 46, "#7CEAF2", 4, 0.34, 1.6, 0.38); m.ring(2, 58, -18, 13, 1.4, "#D8FCFF"); m.star(2, 58, -18.4, 22, "#C8FAFD", 4, 0.3, 1.2, 0.38 + math.pi / 4)
    m.emblem(4, 47, 3.4, CYAN, "#F2FFFF", "#2A8AE0"); m.clouds(x=0, rx=34, rd=24); m.wisp(-46, 84, -4, 1.0, 1); m.wisp(40, 28, 14, 0.8, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("greninjamega", lay)
