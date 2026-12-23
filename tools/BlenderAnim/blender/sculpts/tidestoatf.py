# The female Tidestoat: the male's script (tidestoat.py, untouched) through the kit's variant(), with one pale stripe
# down her back in place of his four narrow ones, two a side: broad, along the spine from under the ring to a point at
# the root of the tails. It is painted, as the cream of the belly is. Nothing else differs.
#   blender --background --factory-startup --python sculpts/tidestoatf.py -- <the export's Tidestoat+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, inside, sibling, args

ti = sibling("tidestoat")
Y, HALF = [-0.26, -0.12, 0.0, 0.12, 0.2, 0.26, 0.31], [0.044, 0.06, 0.067, 0.066, 0.054, 0.03, -0.004]      # half its width along the back; each of his is 0.013


def stripe(k):
    k.paint(lambda P: inside(np.abs(P[:, 0]) - np.interp(P[:, 1], Y, HALF), 0.003) * (P[:, 2] > 0.32) * (P[:, 1] < 0.32), ti.CREAM, on=["chest", "waist", "hips"])


if __name__ == "__main__":
    variant("tidestoat", "tidestoat", *args(), skip=("stripe*",), own=stripe)
