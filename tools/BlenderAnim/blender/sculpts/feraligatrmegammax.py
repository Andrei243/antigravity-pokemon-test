# Mega Dynamax Feraligatr (Feraligatr-Mega-Mmax), a form of this project's own, from its picture (docs/art/reference/gemini/megadynamax):
# its Mega, whole, and over it crystals of violet and ember down its back, arms and tail, horns of ice behind its brow, the emblem on its chest.
#   blender --background --factory-startup --python sculpts/feraligatrmegammax.py -- <the export's Feraligatr-Mega-Mmax.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from maxlib import grow, CRIMSON, DEEP, VIOLET, DVIOLET, CYAN, MAGENTA


def lay(m):
    m.colour("#8E44B8", "fan"); m.colour("#6E3098", "fan2", "rb"); m.colour("#B048C8", "br", "sR", "sL", "bs", "ts1")
    for x, y, d, u, v, r in ((8, 58, -16, 6, 116, 6.0), (18, 56, -18, 34, 108, 5.4), (-2, 60, -16, -16, 104, 4.8), (24, 50, -18, 46, 88, 4.6), (27, 18, None, 38, 38, 3.4)): m.crystal(x, y, d, u, v, None if d is None else d - 6, r, "#7A36B4", "#E2689C", bone="body" if y > 30 else "tail")
    m.crystal(22, 44, None, 34, 60, None, 3.0, "#7A36B4", "#E2689C", bone="armR"); m.crystal(-21, 42, None, -32, 58, None, 3.0, "#7A36B4", "#E2689C", bone="armL")
    m.rod([(-2, 57, 10), (10, 66, 4), (24, 82, 0)], [2.6, 2.6, 0.2], "#4FD9E6", "head"); m.rod([(2, 52, 10), (16, 56, 8), (30, 66, 4)], [2.2, 2.2, 0.2], "#4FD9E6", "head")
    m.emblem(4, 40, 4.6, "#FF7BE0", "#FFF2FF", "#C040D8"); m.clouds(); m.wisp(-34, 84, 0, 0.8, 1); m.wisp(38, 100, -10, 0.8, -1)


if __name__ == "__main__":
    grow("feraligatrmega", lay)
