# The female Buizel: the male's script (buizel.py, untouched) through the kit's variant(), with one pale stripe across
# her back where he has two: his rear stripe (buizel.py's at y 0.07) is covered again in his orange, and the front one
# (at y -0.01) is his. This is from the hint, not a picture: both pictures show Buizel from the front, where the back
# does not show, and the two look the same there. Nothing else differs. Her skeleton is the male's.
#   blender --background --factory-startup --python sculpts/buizelf.py -- <the export's Buizel+f.glb> <out.glb>
# The stripes are paint, so own() lays a last coat of orange over the rear one, a hair larger than it.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sculptkit import variant, inside, smoothstep, args

ORANGE = "#EE8A2C"        # buizel.py's
Y = 0.07                  # his rear stripe


def one(k):
    k.paint(lambda P: inside((((P[:, 1] - Y) / 0.027) ** 2 + (P[:, 0] / 0.087) ** 2 - 1) * 0.02)
            * smoothstep(0.25, 0.27, P[:, 2] + 0.2 * P[:, 1]), ORANGE, on=["body"])


variant("buizel", None, *args(), own=one)
