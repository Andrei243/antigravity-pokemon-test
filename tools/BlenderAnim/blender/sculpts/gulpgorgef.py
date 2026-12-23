# The female Gulpgorge: the male's script (gulpgorge.py, untouched) through the kit's variant(), with shorter whiskers: the
# same two from beside the lips, as thick as his, half as long and curling out at their ends over the upper dark band.
# Nothing else differs.
#   blender --background --factory-startup --python sculpts/gulpgorgef.py -- <the export's Gulpgorge+f.glb> <out.glb>
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sculptkit import variant, tube, outward, sibling, args

gu = sibling("gulpgorge")


def whiskers(k):
    for s in (1, -1):
        P = [gu.surface((0.36 * s, -0.94, 0.55), 0.018), gu.surface((0.405 * s, -0.91, 0.4), 0.019), gu.surface((0.45 * s, -0.885, 0.24), 0.021),
             gu.surface((0.53 * s, -0.84, 0.13), 0.026) + (0, -0.006, 0), gu.surface((0.61 * s, -0.78, 0.17), 0.032) + (0, -0.012, 0), gu.surface((0.65 * s, -0.75, 0.25), 0.03) + (0, -0.012, 0)]
        k.add(f"whisker{'R' if s > 0 else 'L'}", outward(tube(P, [0.018, 0.019, 0.019, 0.018, 0.016, 0.013])), gu.WHISKER, "head", fuse=False)


if __name__ == "__main__":
    variant("gulpgorge", "gulpgorge", *args(), skip=("whisker*",), own=whiskers)
