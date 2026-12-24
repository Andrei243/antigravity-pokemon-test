# Mega Dynamax Decidueye (Decidueye-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it an arrow of spirit light on the string, ghost fire at its brow, the emblem at its breast.
#   blender --background --factory-startup --python sculpts/decidueyemegammax.py -- <the export's Decidueye-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.rod([(18, 62, 30), (-20, 66, 34), (-48, 70, 34)], [1.0, 1.6, 1.2], CYAN, "wingR"); m.crystal(-46, 69.6, 34, -67, 71.6, 34, 6.0, "#58E2E8", "#C6FBFF", bone="wingR", waist=0.25, sides=4, glow=False); m.flame(-48, 66, 34, -36, 58, 34, 2.6, CYAN, None, "wingR"); m.flame(-48, 74, 34, -34, 80, 34, 2.6, CYAN, None, "wingR")
    m.flame(-26, 78, None, -40, 98, 0, 3.6, "#3CCFC8", "#C6FBFF", "head"); m.flame(-12, 82, None, -4, 104, 0, 3.4, "#3CCFC8", "#C6FBFF", "head"); m.emblem(-13, 54, 4.4, "#55E0D8", "#F2FFE8", "#2A9A8C"); m.clouds(x=-16); m.wisp(-50, 38, 10, 0.9, 1); m.wisp(34, 28, 20, 0.9, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("decidueyemega", lay)
