# Mega Dynamax Garchomp (Garchomp-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it scythes and back fin of violet crystal, sand whirling behind its head, the emblem on its chest.
#   blender --background --factory-startup --python sculpts/garchompmegammax.py -- <the export's Garchomp-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.crystal(-36, 74, None, -62, 24, None, 5.4, "#7A3CD0", "#CFA0FA", bone="armL", waist=0.4, sides=4); m.crystal(21, 84, None, -1, 34, None, 5.0, "#7A3CD0", "#CFA0FA", bone="armR", waist=0.4, sides=4); m.crystal(12, 66, -14, 40, 120, -24, 8.0, "#7A3CD0", "#CFA0FA", bone="body", waist=0.5); m.crystal(20, 62, -14, 52, 92, -22, 5.0, "#7A3CD0", "#CFA0FA", bone="body")
    m.rod([(14, 78, -24), (36, 90, -14), (58, 96, 0), (52, 82, 12), (24, 74, 4)], [0.4, 1.9, 2.2, 1.8, 0.3], "#CBAE84", "body", False, 10, "cloth"); m.rod([(20, 86, -28), (46, 104, -18), (66, 88, -4), (44, 72, 6)], [0.3, 1.6, 1.8, 0.3], "#DCC39C", "body", False, 10, "cloth")
    m.emblem(-13, 62, 5.0, "#8CEBF4", "#FFF7D8", "#E050B8"); m.clouds(); m.wisp(-32, 114, 0, 0.9, 1); m.wisp(52, 40, 10, 0.9, -1, VIOLET, DVIOLET)


if __name__ == "__main__":
    grow("garchompmega", lay)
