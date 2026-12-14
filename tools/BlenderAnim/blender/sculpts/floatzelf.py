# The female Floatzel: the male's script (floatzel.py, untouched) through the kit's variant(), with one pale stripe
# across her back where he has two: his lower stripe (floatzel.py's at z 0.42) is covered again in his orange, and the
# upper one (at z 0.5) is his. This is from the hint, not a picture: both pictures show Floatzel from the front, where
# the back does not show, and the two look the same there. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/floatzelf.py -- <the export's Floatzel+f.glb> <out.glb>
# The stripes are paint, so own() lays a last coat of orange over the lower one, a hair larger than it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, inside, smoothstep, args

ORANGE = "#EE8A2C"        # floatzel.py's
Z = 0.42                  # his lower stripe


def one(k):
    k.paint(lambda P: inside((((P[:, 2] - Z) / 0.021) ** 2 + (P[:, 0] / 0.107) ** 2 - 1) * 0.02)
            * smoothstep(0.02, 0.05, P[:, 1]), ORANGE, on=["body"])


variant("floatzel", None, *args(), own=one)
