# The female Totemsight: the male's script (totemsight.py, untouched) through the kit's variant(), with one carved face
# fewer on her cloak: the small third face under the great one's chin is not there. Her carved board ends under the
# mouth, in his point and his red edge drawn up to it, and below it the breast is the plain dark green of his back. Nothing
# else differs.
#   blender --background --factory-startup --python sculpts/totemsightf.py -- <the export's Totemsight+f.glb> <out.glb>
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, sibling, args

to = sibling("totemsight")
UP = 92                                # how far the board's end is drawn up, in the pixels his face is measured in


def board(k):
    f = to.Face(to.Bird(k)); f.n = 100                                     # names of their own
    half = [(93, 296), (96, 330), (94, 392), (74, 408), (68, 440), (68, 592 - UP), (40, 628 - UP), (0, 655 - UP)]
    f([(0, 345)] + half + [(-x, y) for x, y in half[-2::-1]], 0, to.WHITE, both=False, sunk=0.012)
    f([(x, y - UP) for x, y in ((0, 640), (67, 600), (67, 612), (0, 656), (-67, 612), (-67, 600))], 1.5, to.RED, both=False)
    # what his board hid is seen now: the breast under it, in the green of his back (his paint has a pale seam down it)
    k.paint(lambda P: inside(P[:, 2] - 0.4, 0.004) * (P[:, 1] < 0), "#4B7E5A", on=["trunk"])


if __name__ == "__main__":
    # his board (carve0) and the small face with the red edge under it (carve21 to carve32), by the order Face numbers them in
    variant("totemsight", "totemsight", *args(), skip=("carve0",) + tuple(f"carve{i}" for i in range(21, 33)), own=board)
